import os
import json
import torch
from datasets import Dataset

from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    Trainer,
    TrainingArguments,
    DataCollatorForLanguageModeling,
)

from peft import LoraConfig, get_peft_model


# =========================
# Configuration
# =========================

MODEL_NAME = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

DATA_PATH = os.path.join(
    PROJECT_ROOT,
    "shared_data",
    "processed",
    "train_data.json"
)

OUTPUT_DIR = os.path.join(
    PROJECT_ROOT,
    "shared_data",
    "models",
    "lora_adapter"
)

MAX_LENGTH = 256
BATCH_SIZE = 1
GRAD_ACCUM_STEPS = 8
EPOCHS = 2
LEARNING_RATE = 1e-4


# =========================
# Load dataset
# =========================

with open(DATA_PATH, "r", encoding="utf-8") as f:
    raw_data = json.load(f)

texts = [item["text"] for item in raw_data]

dataset = Dataset.from_dict({"text": texts})


# =========================
# Tokenizer
# =========================

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token


def tokenize(batch):
    return tokenizer(
        batch["text"],
        truncation=True,
        padding="max_length",
        max_length=MAX_LENGTH,
    )


tokenized_dataset = dataset.map(
    tokenize,
    batched=True,
    remove_columns=["text"]
)


# =========================
# Model
# =========================

model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME,
    torch_dtype=torch.float32,
    low_cpu_mem_usage=True,
)

# Required for training
model.config.use_cache = False


# =========================
# LoRA configuration
# =========================

lora_config = LoraConfig(
    r=8,
    lora_alpha=16,
    lora_dropout=0.05,
    target_modules=["q_proj", "v_proj"],  # LLaMA-style
    bias="none",
    task_type="CAUSAL_LM",
)

model = get_peft_model(model, lora_config)
model.print_trainable_parameters()


# =========================
# Training arguments
# =========================

training_args = TrainingArguments(
    output_dir=OUTPUT_DIR,
    per_device_train_batch_size=BATCH_SIZE,
    gradient_accumulation_steps=GRAD_ACCUM_STEPS,
    num_train_epochs=EPOCHS,
    learning_rate=LEARNING_RATE,
    logging_steps=10,
    save_strategy="epoch",
    save_total_limit=1,
    report_to="none",
    fp16=False,
    bf16=False,
)


data_collator = DataCollatorForLanguageModeling(
    tokenizer=tokenizer,
    mlm=False,
)


# =========================
# Trainer
# =========================

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_dataset,
    data_collator=data_collator,
)


# =========================
# Train
# =========================

trainer.train()


# =========================
# Save LoRA adapter
# =========================

os.makedirs(OUTPUT_DIR, exist_ok=True)
model.save_pretrained(OUTPUT_DIR)
tokenizer.save_pretrained(OUTPUT_DIR)

print("\n✅ LoRA training complete")
print(f"📦 Adapter saved at: {OUTPUT_DIR}")
