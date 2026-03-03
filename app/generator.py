# app/generator.py

from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch

MODEL_NAME = "google/flan-t5-base"

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)


def generate_answer(question, context_chunks):
    """
    Generate answer strictly grounded in retrieved context.
    """

    context_text = "\n".join(context_chunks)

    prompt = f"""
You are a compliance assistant.

Answer the question using ONLY the context below.
You may summarize the relevant sentences.
If the information is not present in the context, respond with:
"Not found in references."

Context:
{context_text}

Question:
{question}
"""

    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=1024
    ).to(device)

    outputs = model.generate(
        **inputs,
        max_length=200,
        do_sample=False
    )

    response = tokenizer.decode(outputs[0], skip_special_tokens=True)

    return response.strip()