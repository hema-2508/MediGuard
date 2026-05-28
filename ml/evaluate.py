import os
import glob
import joblib
import numpy as np
import pandas as pd
import torch
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from torch_geometric.data import Data

from gnn_model_v2 import GNNModel


# =====================================================
# CONFIG
# =====================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
MODEL_DIR = os.path.join(BASE_DIR, "models", "saved")

MODEL_PATH = os.path.join(MODEL_DIR, "gnn_v2.pth")
ENCODER_PATH = os.path.join(MODEL_DIR, "encoder.pkl")

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

FEATURE_DIM = 32
HIDDEN_DIM = 64


# =====================================================
# LABEL MAP
# =====================================================
LABEL_MAP = {
    "minor": 0.25,
    "moderate": 0.60,
    "major": 0.95
}


# =====================================================
# CLEANERS
# =====================================================
def clean_text(x):
    if pd.isna(x):
        return ""
    return str(x).strip().lower()


def map_risk(label):
    if pd.isna(label):
        return None

    label = clean_text(label)

    return LABEL_MAP.get(label, None)


# =====================================================
# LOAD DATASET
# =====================================================
def load_dataset():
    files = glob.glob(os.path.join(DATA_DIR, "*.csv"))

    dfs = []

    for file in files:
        df = pd.read_csv(file)

        df = df[["Drug_A", "Drug_B", "Level"]].copy()

        df["Drug_A"] = df["Drug_A"].apply(clean_text)
        df["Drug_B"] = df["Drug_B"].apply(clean_text)

        df["risk"] = df["Level"].apply(map_risk)

        df = df.dropna(subset=["Drug_A", "Drug_B", "risk"])

        dfs.append(df[["Drug_A", "Drug_B", "risk"]])

    data = pd.concat(dfs, ignore_index=True)

    return data


# =====================================================
# BUILD GRAPH
# =====================================================
def build_graph(df, encoder):
    df["drug1_id"] = encoder.transform(df["Drug_A"])
    df["drug2_id"] = encoder.transform(df["Drug_B"])

    edge_index = torch.tensor(
        np.vstack([
            df["drug1_id"].values,
            df["drug2_id"].values
        ]),
        dtype=torch.long
    )

    edge_attr = torch.tensor(
        df["risk"].values,
        dtype=torch.float
    )

    x = torch.randn(
        (len(encoder.classes_), FEATURE_DIM),
        dtype=torch.float
    )

    return Data(
        x=x,
        edge_index=edge_index,
        edge_attr=edge_attr
    ).to(DEVICE)


# =====================================================
# RISK CATEGORY
# =====================================================
def category(score):
    if score < 0.30:
        return "LOW"
    elif score < 0.75:
        return "MODERATE"
    return "HIGH"


# =====================================================
# MAIN EVALUATION
# =====================================================
def evaluate():
    print("Loading model...")

    encoder = joblib.load(ENCODER_PATH)

    model = GNNModel(
        feature_dim=FEATURE_DIM,
        hidden_dim=HIDDEN_DIM
    ).to(DEVICE)

    model.load_state_dict(
        torch.load(MODEL_PATH, map_location=DEVICE)
    )

    model.eval()

    df = load_dataset()

    # only keep known drugs
    df = df[
        df["Drug_A"].isin(encoder.classes_) &
        df["Drug_B"].isin(encoder.classes_)
    ].reset_index(drop=True)

    data = build_graph(df, encoder)

    with torch.no_grad():
        emb = model(data.x, data.edge_index)

        preds = model.predict_edge(
            emb,
            data.edge_index
        )

    y_true = data.edge_attr.cpu().numpy()
    y_pred = preds.cpu().numpy()

    mse = mean_squared_error(y_true, y_pred)
    mae = mean_absolute_error(y_true, y_pred)
    r2 = r2_score(y_true, y_pred)

    print("\n==============================")
    print("MEDIGUARD MODEL EVALUATION")
    print("==============================")
    print("Rows:", len(df))
    print("MSE :", round(mse, 4))
    print("MAE :", round(mae, 4))
    print("R2  :", round(r2, 4))

    print("\nSample Predictions:")
    print("-" * 70)

    sample = df.sample(
        n=min(15, len(df)),
        random_state=42
    ).reset_index(drop=True)

    for i in range(len(sample)):
        a = sample.loc[i, "Drug_A"]
        b = sample.loc[i, "Drug_B"]

        id1 = encoder.transform([a])[0]
        id2 = encoder.transform([b])[0]

        edge = torch.tensor(
            [[id1], [id2]],
            dtype=torch.long
        ).to(DEVICE)

        with torch.no_grad():
            score = model.predict_edge(emb, edge).item()

        print(
            f"{a:20s} + {b:20s} "
            f"=> {round(score,3)} "
            f"({category(score)})"
        )


# =====================================================
# RUN
# =====================================================
if __name__ == "__main__":
    evaluate()