# ml/train_model_v3.py

import os
import glob
import random
import joblib
import numpy as np
import pandas as pd

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader

from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, f1_score

# =====================================================
# CONFIG
# =====================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
SAVE_DIR = os.path.join(BASE_DIR, "models", "saved")

os.makedirs(SAVE_DIR, exist_ok=True)

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

RANDOM_STATE = 42
BATCH_SIZE = 512
EPOCHS = 25
LR = 0.001
EMBED_DIM = 64
HIDDEN_DIM = 128

random.seed(RANDOM_STATE)
np.random.seed(RANDOM_STATE)
torch.manual_seed(RANDOM_STATE)

LABEL_MAP = {
    "minor": 0,
    "moderate": 1,
    "major": 2,
    "no interaction": 3
}

IDX_TO_LABEL = {
    0: "Minor",
    1: "Moderate",
    2: "Major",
    3: "No Interaction"
}


# =====================================================
# LOAD DATA
# =====================================================
def load_csv_data():
    files = glob.glob(os.path.join(DATA_DIR, "*.csv"))

    all_df = []

    for file in files:
        df = pd.read_csv(file)

        cols = [c.strip() for c in df.columns]
        df.columns = cols

        df = df[["Drug_A", "Drug_B", "Level"]]

        df["Drug_A"] = df["Drug_A"].astype(str).str.strip().str.lower()
        df["Drug_B"] = df["Drug_B"].astype(str).str.strip().str.lower()
        df["Level"] = df["Level"].astype(str).str.strip().str.lower()

        df = df[df["Level"].isin(["minor", "moderate", "major"])]

        df["label"] = df["Level"].map(LABEL_MAP)

        all_df.append(df)

    df = pd.concat(all_df, ignore_index=True)

    # ----------------------------------------------
    # Negative sampling (No Interaction)
    # ----------------------------------------------
    print("Generating negative samples...")

    drugs = list(set(df["Drug_A"]).union(set(df["Drug_B"])))
    known_pairs = set(
        tuple(sorted([a, b]))
        for a, b in zip(df["Drug_A"], df["Drug_B"])
    )

    negatives = []

    while len(negatives) < 12000:
        a = random.choice(drugs)
        b = random.choice(drugs)

        if a == b:
            continue

        key = tuple(sorted([a, b]))

        if key in known_pairs:
            continue

        negatives.append([a, b, 3])

    neg_df = pd.DataFrame(
        negatives,
        columns=["Drug_A", "Drug_B", "label"]
    )

    df = pd.concat(
        [
            df[["Drug_A", "Drug_B", "label"]],
            neg_df
        ],
        ignore_index=True
    )

    return df


# =====================================================
# DATASET
# =====================================================
class InteractionDataset(Dataset):
    def __init__(self, df):
        self.a = df["a_idx"].values
        self.b = df["b_idx"].values
        self.y = df["label"].values

    def __len__(self):
        return len(self.y)

    def __getitem__(self, idx):
        return (
            torch.tensor(self.a[idx], dtype=torch.long),
            torch.tensor(self.b[idx], dtype=torch.long),
            torch.tensor(self.y[idx], dtype=torch.long),
        )


# =====================================================
# MODEL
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
# TRAIN
# =====================================================
def train():
    print("Loading dataset...")
    df = load_csv_data()

    print("Rows:", len(df))

    encoder = LabelEncoder()

    all_drugs = pd.concat(
        [df["Drug_A"], df["Drug_B"]],
        ignore_index=True
    ).unique()

    encoder.fit(all_drugs)

    df["a_idx"] = encoder.transform(df["Drug_A"])
    df["b_idx"] = encoder.transform(df["Drug_B"])

    train_df, val_df = train_test_split(
        df,
        test_size=0.20,
        random_state=RANDOM_STATE,
        stratify=df["label"]
    )

    train_ds = InteractionDataset(train_df)
    val_ds = InteractionDataset(val_df)

    train_loader = DataLoader(
        train_ds,
        batch_size=BATCH_SIZE,
        shuffle=True
    )

    val_loader = DataLoader(
        val_ds,
        batch_size=BATCH_SIZE,
        shuffle=False
    )

    model = PairInteractionModel(
        num_drugs=len(encoder.classes_)
    ).to(DEVICE)

    class_counts = train_df["label"].value_counts().sort_index().values
    weights = 1.0 / class_counts
    weights = weights / weights.sum()

    weights = torch.tensor(
        weights,
        dtype=torch.float32
    ).to(DEVICE)

    criterion = nn.CrossEntropyLoss(weight=weights)
    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=LR
    )

    best_f1 = 0.0

    print("Training started...")

    for epoch in range(EPOCHS):
        model.train()

        total_loss = 0

        for a, b, y in train_loader:
            a = a.to(DEVICE)
            b = b.to(DEVICE)
            y = y.to(DEVICE)

            optimizer.zero_grad()

            logits = model(a, b)

            loss = criterion(logits, y)

            loss.backward()
            optimizer.step()

            total_loss += loss.item()

        # ----------------------------------
        # Validation
        # ----------------------------------
        model.eval()

        preds = []
        actual = []

        with torch.no_grad():
            for a, b, y in val_loader:
                a = a.to(DEVICE)
                b = b.to(DEVICE)

                logits = model(a, b)

                p = torch.argmax(logits, dim=1).cpu().numpy()

                preds.extend(p)
                actual.extend(y.numpy())

        macro_f1 = f1_score(
            actual,
            preds,
            average="macro"
        )

        print(
            f"Epoch {epoch+1}/{EPOCHS} | "
            f"Loss {total_loss:.4f} | "
            f"Val F1 {macro_f1:.4f}"
        )

        if macro_f1 > best_f1:
            best_f1 = macro_f1

            torch.save(
                model.state_dict(),
                os.path.join(
                    SAVE_DIR,
                    "model_v3.pth"
                )
            )

            joblib.dump(
                encoder,
                os.path.join(
                    SAVE_DIR,
                    "encoder_v3.pkl"
                )
            )

    # ----------------------------------
    # Final Report
    # ----------------------------------
    print("\nBest Val F1:", round(best_f1, 4))
    print("\nSaved:")
    print("model_v3.pth")
    print("encoder_v3.pkl")

    print("\nClassification Report:")
    print(
        classification_report(
            actual,
            preds,
            target_names=[
                "Minor",
                "Moderate",
                "Major",
                "No Interaction"
            ]
        )
    )


# =====================================================
# MAIN
# =====================================================
if __name__ == "__main__":
    train()