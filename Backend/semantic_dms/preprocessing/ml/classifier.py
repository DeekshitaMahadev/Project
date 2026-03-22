import joblib
import json
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "model_store"

classifier = joblib.load(MODEL_DIR / "classifier.joblib")

with open(MODEL_DIR / "labels.json") as f:
    LABELS = json.load(f)


def predict_department(embedding):
    """
    Returns predicted department + confidence
    """

    # 🔥 PATCH FIXES
    if not hasattr(classifier, "multi_class"):
        classifier.multi_class = "auto"

    if not hasattr(classifier, "classes_"):
        classifier.classes_ = np.array(list(LABELS.values()))

    probs = classifier.predict_proba([embedding])[0]
    idx = int(np.argmax(probs))

    return {
        "predicted_department": LABELS[str(idx)],
        "confidence": float(probs[idx])
    }
