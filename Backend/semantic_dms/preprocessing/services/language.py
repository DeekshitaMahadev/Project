from langdetect import detect
import re


def detect_language(text):
    # Malayalam Unicode block
    if re.search(r'[\u0D00-\u0D7F]', text):
        return "ml"

    try:
        lang = detect(text)
        if lang == "ml":
            return "ml"
        return "en"
    except:
        return "unknown"
