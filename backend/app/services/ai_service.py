# backend/app/services/ai_service.py

import os
import sys
import difflib
import joblib
import torch
import torch.nn as nn

# =====================================================
# PATH SETUP
# =====================================================
ROOT_DIR = "/app"
ML_DIR = os.path.join(ROOT_DIR, "ml")
MODEL_DIR = os.path.join(ML_DIR, "models", "saved")

sys.path.append(ML_DIR)

# =====================================================
# CONFIG
# =====================================================
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

MODEL_PATH = os.path.join(MODEL_DIR, "model_v3.pth")
ENCODER_PATH = os.path.join(MODEL_DIR, "encoder_v3.pkl")

EMBED_DIM = 64
HIDDEN_DIM = 128

# =====================================================
# MODEL ARCHITECTURE
# =====================================================
class PairInteractionModel(nn.Module):
    def __init__(self, num_drugs):
        super().__init__()

        self.embedding = nn.Embedding(
            num_embeddings=num_drugs,
            embedding_dim=EMBED_DIM
        )

        self.fc1 = nn.Linear(EMBED_DIM * 2, HIDDEN_DIM)
        self.fc2 = nn.Linear(HIDDEN_DIM, 64)
        self.out = nn.Linear(64, 4)

        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.25)

    def forward(self, drug_a, drug_b):
        emb_a = self.embedding(drug_a)
        emb_b = self.embedding(drug_b)

        x = torch.cat([emb_a, emb_b], dim=1)

        x = self.relu(self.fc1(x))
        x = self.dropout(x)

        x = self.relu(self.fc2(x))
        x = self.dropout(x)

        x = self.out(x)

        return x


# =====================================================
# LABELS
# =====================================================
IDX_TO_LABEL = {
    0: "Minor",
    1: "Moderate",
    2: "Major",
    3: "No Interaction"
}

SEVERITY_SCORE = {
    "Minor": 0.30,
    "Moderate": 0.65,
    "Major": 0.95,
    "No Interaction": 0.05
}

# =====================================================
# COMMON SYNONYMS
# =====================================================
SYNONYMS = {
    "aspirin": "acetylsalicylic acid",
    "tylenol": "acetaminophen",
    "paracetamol": "acetaminophen",
    "coumadin": "warfarin",
    "advil": "ibuprofen",
    "motrin": "ibuprofen",
    "lipitor": "atorvastatin",
    "glucophage": "metformin",
    "panadol": "acetaminophen"
}

# =====================================================
# LOAD MODEL
# =====================================================
model = None
encoder = None


def load_ai_model():
    global model, encoder

    if model is not None and encoder is not None:
        return

    encoder = joblib.load(ENCODER_PATH)

    model = PairInteractionModel(
        num_drugs=len(encoder.classes_)
    ).to(DEVICE)

    model.load_state_dict(
        torch.load(MODEL_PATH, map_location=DEVICE)
    )

    model.eval()

    print("AI model_v3 loaded successfully")


load_ai_model()


# =====================================================
# HELPERS
# =====================================================
def normalize(text):
    name = str(text).strip().lower()

    if name in SYNONYMS:
        return SYNONYMS[name]

    return name


def fuzzy_match(name):
    matches = difflib.get_close_matches(
        name,
        encoder.classes_,
        n=1,
        cutoff=0.82
    )

    if matches:
        return matches[0]

    return None


def resolve_drug_name(name):
    name = normalize(name)

    if name in encoder.classes_:
        return name

    match = fuzzy_match(name)

    if match:
        return match

    return None


def unknown_drug_response():
    return {
        "ai_score": 0.10,
        "severity": "Low",
        "predicted_label": "Unknown",
        "confidence": 0.0
    }


def convert_label_to_severity(label):
    if label == "Major":
        return "High"
    elif label == "Moderate":
        return "Medium"
    return "Low"


# =====================================================
# MAIN INFERENCE
# =====================================================
def ai_predict_interaction(drug_a, drug_b):
    try:
        drug_a = resolve_drug_name(drug_a)
        drug_b = resolve_drug_name(drug_b)

        if not drug_a or not drug_b:
            return unknown_drug_response()

        a_idx = encoder.transform([drug_a])[0]
        b_idx = encoder.transform([drug_b])[0]

        a_tensor = torch.tensor(
            [a_idx],
            dtype=torch.long
        ).to(DEVICE)

        b_tensor = torch.tensor(
            [b_idx],
            dtype=torch.long
        ).to(DEVICE)

        with torch.no_grad():
            logits = model(a_tensor, b_tensor)

            probs = torch.softmax(
                logits,
                dim=1
            ).cpu().numpy()[0]

        pred_idx = int(probs.argmax())

        predicted_label = IDX_TO_LABEL[pred_idx]

        confidence = float(probs[pred_idx])

        base_score = SEVERITY_SCORE[predicted_label]

        ai_score = round(
            (base_score * 0.70) + (confidence * 0.30),
            3
        )

        severity = convert_label_to_severity(
            predicted_label
        )

        return {
            "ai_score": ai_score,
            "severity": severity,
            "predicted_label": predicted_label,
            "confidence": round(confidence, 3),
            "resolved_pair": [drug_a, drug_b]
        }

    except Exception as e:
        print("AI prediction error:", e)

        return {
            "ai_score": 0.10,
            "severity": "Low",
            "predicted_label": "Error",
            "confidence": 0.0
        }