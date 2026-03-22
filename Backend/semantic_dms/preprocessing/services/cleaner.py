import re


def clean_text(text):
    text = text.lower()
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\x00-\x7F\u0D00-\u0D7F]+', ' ', text)
    return text.strip()
