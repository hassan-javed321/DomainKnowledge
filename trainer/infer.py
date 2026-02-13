import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel
import os

# =========================
# Paths & config
# =========================

BASE_MODEL = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

LORA_PATH = os.path.join(
    PROJECT_ROOT,
    "shared_data",
    "models",
    "lora_adapter"
)

MAX_NEW_TOKENS = 120
TEMPERATURE = 0.2
TOP_P = 0.95


# =========================
# Load tokenizer
# =========================

tokenizer = AutoTokenizer.from_pretrained(LORA_PATH)

if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token


# =========================
# Load base model
# =========================

model = AutoModelForCausalLM.from_pretrained(
    BASE_MODEL,
    torch_dtype=torch.float32,
    low_cpu_mem_usage=True,
)

# =========================
# Attach LoRA adapter
# =========================

model = PeftModel.from_pretrained(model, LORA_PATH)
model.eval()


# =========================
# Inference function
# =========================

def generate(prompt: str):
    messages = [
        {"role": "system", "content": "You are a geoscience expert."},
        {"role": "user", "content": prompt},
    ]

    enc = tokenizer.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        return_tensors="pt"
    )

    # 🔑 THIS IS THE KEY LINE
    input_ids = enc["input_ids"]

    with torch.no_grad():
        outputs = model.generate(
            input_ids=input_ids,
            max_new_tokens=MAX_NEW_TOKENS,
            temperature=0.2,
            top_p=0.95,
            do_sample=True,
            eos_token_id=tokenizer.eos_token_id,
        )

    return tokenizer.decode(outputs[0], skip_special_tokens=True)




# =========================
# Test prompts
# =========================

if __name__ == "__main__":
    prompts = [
        "Explain lithology in geology.",
        "Which do you like more, KFC or McDonald’s?"
    ]

    for p in prompts:
        print("\n" + "=" * 80)
        print("PROMPT:")
        print(p)
        print("\nRESPONSE:")
        print(generate(p))
