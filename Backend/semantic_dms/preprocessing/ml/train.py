import os
import json
import joblib
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# =========================
# PATHS
# =========================

BASE_DIR = os.path.dirname(__file__)
MODEL_DIR = os.path.join(BASE_DIR, "model_store")
os.makedirs(MODEL_DIR, exist_ok=True)

CENTROID_PATH = os.path.join(MODEL_DIR, "classifier.joblib")
LABELS_PATH = os.path.join(MODEL_DIR, "labels.json")

# =========================
# EMBEDDING MODEL
# =========================

_embedder = SentenceTransformer("all-MiniLM-L6-v2")

# =========================
# TRAINING DATA (MINIMAL BUT HONEST)
# =========================

TRAIN_DATA = [

    # =========================
    # HR DOCUMENTS (30)
    # =========================
    ("employee leave policy and attendance rules", "HR"),
    ("payroll structure and salary disbursement process", "HR"),
    ("recruitment and onboarding procedures for new employees", "HR"),
    ("performance appraisal and annual review guidelines", "HR"),
    ("human resource compliance document", "HR"),
    ("employee code of conduct and workplace ethics", "HR"),
    ("training and development policy for staff", "HR"),
    ("promotion criteria and career progression framework", "HR"),
    ("grievance redressal mechanism for employees", "HR"),
    ("termination policy and exit formalities", "HR"),
    ("employee benefits and insurance coverage details", "HR"),
    ("attendance tracking system and shift allocation", "HR"),
    ("leave encashment and holiday policy", "HR"),
    ("staff recruitment advertisement and eligibility norms", "HR"),
    ("organizational hierarchy and reporting structure", "HR"),
    ("internal transfer and role reassignment policy", "HR"),
    ("employee engagement and feedback survey report", "HR"),
    ("work from home and remote working guidelines", "HR"),
    ("disciplinary action and warning notice", "HR"),
    ("contract employee terms and conditions", "HR"),
    ("salary revision circular for employees", "HR"),
    ("probation period evaluation report", "HR"),
    ("human resource audit findings", "HR"),
    ("employee welfare and well being initiatives", "HR"),
    ("training attendance and certification records", "HR"),
    ("employee identification and access control policy", "HR"),
    ("sexual harassment prevention policy", "HR"),
    ("staff leave application processing document", "HR"),
    ("human resources department internal memo", "HR"),
    ("employee retirement and pension benefits", "HR"),

    # =========================
    # FINANCE DOCUMENTS (30)
    # =========================
    ("vendor invoice settlement and payment approval", "Finance"),
    ("budget allocation and departmental expenditure report", "Finance"),
    ("financial audit report and observations", "Finance"),
    ("tax filing and gst compliance document", "Finance"),
    ("profit and loss statement for the financial year", "Finance"),
    ("balance sheet and cash flow analysis", "Finance"),
    ("expense reimbursement claim processing", "Finance"),
    ("procurement cost analysis and vendor comparison", "Finance"),
    ("annual financial planning and forecasting", "Finance"),
    ("internal financial control and accounting policy", "Finance"),
    ("bank reconciliation statement", "Finance"),
    ("capital expenditure approval note", "Finance"),
    ("operational cost reduction proposal", "Finance"),
    ("vendor contract financial terms", "Finance"),
    ("billing and invoicing guidelines", "Finance"),
    ("financial risk assessment report", "Finance"),
    ("payment delay notice and outstanding dues", "Finance"),
    ("investment appraisal and return analysis", "Finance"),
    ("loan agreement and repayment schedule", "Finance"),
    ("tax deduction and statutory compliance", "Finance"),
    ("monthly expenditure summary", "Finance"),
    ("financial variance analysis report", "Finance"),
    ("cost center allocation document", "Finance"),
    ("accounts payable and receivable statement", "Finance"),
    ("fund utilization certificate", "Finance"),
    ("budget revision approval memo", "Finance"),
    ("financial governance and compliance circular", "Finance"),
    ("audit trail and transaction log review", "Finance"),
    ("departmental expense approval workflow", "Finance"),
    ("financial policy update notification", "Finance"),

    # =========================
    # ENGINEERING DOCUMENTS (30)
    # =========================
    ("structural analysis and design calculation report", "Engineering"),
    ("machine maintenance and inspection schedule", "Engineering"),
    ("technical feasibility and system architecture document", "Engineering"),
    ("manufacturing process workflow description", "Engineering"),
    ("equipment calibration and testing procedure", "Engineering"),
    ("engineering drawing and specification sheet", "Engineering"),
    ("software system design documentation", "Engineering"),
    ("network infrastructure layout and configuration", "Engineering"),
    ("quality assurance and testing report", "Engineering"),
    ("production process optimization study", "Engineering"),
    ("engineering change request document", "Engineering"),
    ("technical implementation plan", "Engineering"),
    ("failure analysis and root cause report", "Engineering"),
    ("maintenance log for machinery and equipment", "Engineering"),
    ("engineering project progress report", "Engineering"),
    ("technical standard operating procedures", "Engineering"),
    ("installation and commissioning guidelines", "Engineering"),
    ("control system design specification", "Engineering"),
    ("technical evaluation and benchmarking report", "Engineering"),
    ("engineering procurement and materials list", "Engineering"),
    ("manufacturing defect analysis", "Engineering"),
    ("system integration and testing document", "Engineering"),
    ("engineering risk mitigation plan", "Engineering"),
    ("production downtime analysis report", "Engineering"),
    ("technical review and approval memo", "Engineering"),
    ("equipment lifecycle management report", "Engineering"),
    ("engineering compliance checklist", "Engineering"),
    ("technical troubleshooting guide", "Engineering"),
    ("plant maintenance planning document", "Engineering"),
    ("engineering operations manual", "Engineering"),

    # =========================
    # SAFETY DOCUMENTS (30)
    # =========================
    ("fire safety compliance notice", "Safety"),
    ("emergency evacuation procedure and drill report", "Safety"),
    ("workplace hazard identification and risk assessment", "Safety"),
    ("industrial safety audit findings", "Safety"),
    ("accident investigation and incident report", "Safety"),
    ("personal protective equipment usage guidelines", "Safety"),
    ("occupational health and safety policy", "Safety"),
    ("chemical handling and storage safety procedures", "Safety"),
    ("electrical safety inspection report", "Safety"),
    ("safety training and awareness program details", "Safety"),
    ("fire extinguisher inspection and maintenance log", "Safety"),
    ("emergency response and disaster management plan", "Safety"),
    ("safety signage and warning notice", "Safety"),
    ("unsafe condition and corrective action report", "Safety"),
    ("work permit and confined space safety guidelines", "Safety"),
    ("safety compliance checklist", "Safety"),
    ("accident prevention and safety improvement plan", "Safety"),
    ("hazardous material handling protocol", "Safety"),
    ("first aid and medical emergency procedures", "Safety"),
    ("safety violation and penalty notice", "Safety"),
    ("risk mitigation measures and safety controls", "Safety"),
    ("machine guarding and operational safety document", "Safety"),
    ("workplace ergonomics and safety assessment", "Safety"),
    ("safety incident trend analysis", "Safety"),
    ("emergency contact and safety escalation matrix", "Safety"),
    ("safety inspection observation report", "Safety"),
    ("fire drill and evacuation performance review", "Safety"),
    ("industrial safety training attendance record", "Safety"),
    ("safety management system documentation", "Safety"),
    ("health and safety compliance circular", "Safety"),
]


# =========================
# TRAINING (RUN ONCE)
# =========================

def _train_and_save():
    """
    Trains a centroid-based semantic classifier and saves it.
    Stored at the same path as the old LogisticRegression model
    so existing code does NOT break.
    """
    label_groups = {}

    for text, label in TRAIN_DATA:
        label_groups.setdefault(label, []).append(text)

    centroids = {}

    for label, texts in label_groups.items():
        embeddings = _embedder.encode(texts)
        centroids[label] = np.mean(embeddings, axis=0)

    # Save centroids in place of old classifier
    joblib.dump(centroids, CENTROID_PATH)

    # Save label list (kept for compatibility)
    with open(LABELS_PATH, "w") as f:
        json.dump(list(centroids.keys()), f, indent=2)

    print("✅ Semantic centroid classifier trained and saved successfully")


# Train automatically if model not present
if not os.path.exists(CENTROID_PATH):
    _train_and_save()


# =========================
# PREDICTION (API COMPATIBLE)
# =========================

def predict_department(embedding, confidence_threshold=0.6):
    """
    Predicts department using cosine similarity.
    Signature kept compatible with existing pipeline code.
    """

    centroids = joblib.load(CENTROID_PATH)

    scores = {}

    for label, centroid in centroids.items():
        similarity = cosine_similarity(
            [embedding], [centroid]
        )[0][0]
        scores[label] = float(similarity)

    predicted_label = max(scores, key=scores.get)
    confidence = scores[predicted_label]

    # Defensive handling (prevents false mismatches)
    if confidence < confidence_threshold:
        return {
            "predicted_department": "Unknown",
            "confidence": confidence
        }

    return {
        "predicted_department": predicted_label,
        "confidence": confidence
    }
