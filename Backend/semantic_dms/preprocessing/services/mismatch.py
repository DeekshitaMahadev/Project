CONFIDENCE_THRESHOLD = 0.75

def detect_mismatch(uploaded_department, predicted_department, confidence):
    if uploaded_department != predicted_department and confidence >= CONFIDENCE_THRESHOLD:
        return True
    return False
