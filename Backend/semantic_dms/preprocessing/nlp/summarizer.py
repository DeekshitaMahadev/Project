from transformers import pipeline
from .utils import chunk_text

# -------------------------------------------------
# Load model ONCE at import time (VERY IMPORTANT)
# -------------------------------------------------

summarizer = pipeline(
    task="summarization",
    model="sshleifer/distilbart-cnn-12-6", #faster model
    # model="facebook/bart-large-cnn",
    device=-1  # CPU
)

# Minimum words required to summarize
MIN_WORDS = 40


def summarize_text(text: str) -> str:
    """
    Safely summarize text using a transformer model.
    Returns original text if too short or if summarization fails.
    """

    if not text:
        return ""

    words = text.split()
    if len(words) < MIN_WORDS:
        # Too short to summarize meaningfully
        return text

    summaries = []

    # Smaller chunks = faster + safer
    for chunk in chunk_text(text, max_words=300):
        chunk = chunk.strip()
        if not chunk:
            continue

        try:
            result = summarizer(
                chunk,
                max_length=120,
                min_length=40,
                do_sample=False
            )

            if result and isinstance(result, list):
                summaries.append(result[0]["summary_text"])

        except Exception:
            # If model fails on a chunk, skip it
            continue

    if not summaries:
        # Fallback: return original text
        return text

    return " ".join(summaries)
