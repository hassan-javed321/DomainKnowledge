import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel
from pathlib import Path
import time

# =========================
# GLOBAL SINGLETONS
# =========================
model = None
tokenizer = None

BASE_MODEL = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"

ADAPTER_PATH = str(
    Path(__file__).resolve().parent.parent
    / "shared_data"
    / "models"
    / "lora_adapter"
)


# =========================
# WAIT FOR ADAPTER (DO NOT CHANGE PATH)
# =========================
def wait_for_adapter():
    adapter_dir = Path(ADAPTER_PATH)
    print(f"⏳ Waiting for LoRA adapter at: {adapter_dir}")

    while not adapter_dir.exists():
        print("⏳ Adapter not found yet... retrying in 3s")
        time.sleep(3)

    print("✅ LoRA adapter found")

# =========================
# LOAD MODEL (SINGLETON)
# =========================
def load_model():
    global model, tokenizer

    if model is not None and tokenizer is not None:
        return

    # 🔒 ensure trainer finished
    wait_for_adapter()

    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)

    base_model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL,
        device_map="cpu",
        torch_dtype=torch.float32
    )

    model = PeftModel.from_pretrained(base_model, ADAPTER_PATH)
    model.eval()

    print("✅ Base model + LoRA adapter loaded")

# =========================
# PROMPT FORMAT
# =========================
def build_prompt(user_prompt: str) -> str:
    return f"""<|system|>
You are a geoscience expert.
<|user|>
{user_prompt}
<|assistant|>
"""

# =========================
# GENERATION
# =========================
def generate_text(prompt: str) -> str:
    formatted_prompt = build_prompt(prompt)

    inputs = tokenizer(
        formatted_prompt,
        return_tensors="pt"
    )

    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=200,
            temperature=0.2,
            top_p=0.95,
            do_sample=True
        )

    decoded = tokenizer.decode(output[0], skip_special_tokens=True)
    return decoded.split("<|assistant|>")[-1].strip()
