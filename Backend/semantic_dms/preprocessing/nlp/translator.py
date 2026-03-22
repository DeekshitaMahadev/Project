from transformers import MarianMTModel, MarianTokenizer
import re

# -----------------------------
# LOAD MODELS (ONCE)
# -----------------------------

# English → Malayalam
en_ml_tokenizer = MarianTokenizer.from_pretrained("Helsinki-NLP/opus-mt-en-ml")
en_ml_model = MarianMTModel.from_pretrained("Helsinki-NLP/opus-mt-en-ml")

# Malayalam → English
ml_en_tokenizer = MarianTokenizer.from_pretrained("Helsinki-NLP/opus-mt-ml-en")
ml_en_model = MarianMTModel.from_pretrained("Helsinki-NLP/opus-mt-ml-en")


# -----------------------------
# HELPERS
# -----------------------------

def split_into_chunks(text, max_words=120):
    """
    Split text into sentence-aware chunks.
    """
    sentences = re.split(r'(?<=[.!?।])\s+', text)
    chunks = []
    current_chunk = []

    word_count = 0

    for sentence in sentences:
        words = sentence.split()
        word_count += len(words)
        current_chunk.append(sentence)

        if word_count >= max_words:
            chunks.append(" ".join(current_chunk))
            current_chunk = []
            word_count = 0

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks


# -----------------------------
# TRANSLATION
# -----------------------------

def translate(text: str, source_lang: str) -> str:
    if not text or len(text.strip()) < 20:
        return text

    if source_lang == "en":
        tokenizer, model = en_ml_tokenizer, en_ml_model
    elif source_lang == "ml":
        tokenizer, model = ml_en_tokenizer, ml_en_model
    else:
        return text

    chunks = split_into_chunks(text)
    translated_chunks = []

    for chunk in chunks:
        if not chunk.strip():
            continue

        inputs = tokenizer(
            chunk,
            return_tensors="pt",
            truncation=True,
            max_length=512
        )

        outputs = model.generate(
            **inputs,
            max_length=512,
            num_beams=4,
            early_stopping=True
        )

        translated_text = tokenizer.decode(
            outputs[0],
            skip_special_tokens=True
        )

        translated_chunks.append(translated_text)

    return " ".join(translated_chunks)
