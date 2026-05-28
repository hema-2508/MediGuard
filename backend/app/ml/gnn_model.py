# import torch
# import torch.nn as nn
# import torch.nn.functional as F
# import pandas as pd
# import os
# import json
# from torch_geometric.data import Data
# from torch_geometric.nn import GCNConv
# from sklearn.preprocessing import LabelEncoder
# import joblib

# # =========================
# # 🔧 DEVICE
# # =========================
# device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# # =========================
# # 📊 LOAD DATA
# # =========================
# def load_data():
#     df = pd.read_csv("data/interactions.csv")

#     # ✅ Rename your actual columns
#     df.rename(columns={
#         "Drug 1": "drug1",
#         "Drug 2": "drug2",
#         "Interaction Description": "description"
#     }, inplace=True)

#     df = df.dropna()

#     # ✅ Since no severity column → create default
#     df["severity"] = "moderate"

#     encoder = LabelEncoder()

#     all_drugs = pd.concat([df["drug1"], df["drug2"]]).unique()
#     encoder.fit(all_drugs)

#     df["drug1_id"] = encoder.transform(df["drug1"])
#     df["drug2_id"] = encoder.transform(df["drug2"])

#     # ✅ Risk mapping
#     severity_map = {
#         "low": 0.3,
#         "moderate": 0.6,
#         "high": 0.9
#     }

#     df["risk"] = df["severity"].map(severity_map).fillna(0.5)

#     return df, encoder, len(all_drugs)

# # =========================
# # 🔗 BUILD GRAPH
# # =========================
# def build_graph(df, num_nodes):
#     edge_index = torch.tensor([
#         df["drug1_id"].values,
#         df["drug2_id"].values
#     ], dtype=torch.long)

#     edge_attr = torch.tensor(df["risk"].values, dtype=torch.float)

#     x = torch.eye(num_nodes)

#     data = Data(x=x, edge_index=edge_index, edge_attr=edge_attr)
#     return data.to(device)

# # =========================
# # 🧠 GNN MODEL
# # =========================
# class GNNModel(nn.Module):
#     def __init__(self, in_channels, hidden_channels=64):
#         super().__init__()
#         self.conv1 = GCNConv(in_channels, hidden_channels)
#         self.conv2 = GCNConv(hidden_channels, hidden_channels)
#         self.lin = nn.Linear(hidden_channels * 2, 1)

#     def forward(self, x, edge_index):
#         x = self.conv1(x, edge_index)
#         x = F.relu(x)
#         x = self.conv2(x, edge_index)
#         return x

#     def predict_edge(self, node_emb, edge_index):
#         src = node_emb[edge_index[0]]
#         dst = node_emb[edge_index[1]]
#         out = torch.cat([src, dst], dim=1)
#         return self.lin(out).squeeze()

# # =========================
# # 🏋️ TRAIN FUNCTION
# # =========================
# def train_model(epochs=70):
#     print("🚀 Training started on:", device)

#     df, encoder, num_nodes = load_data()
#     data = build_graph(df, num_nodes)

#     model = GNNModel(num_nodes).to(device)

#     optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
#     loss_fn = nn.MSELoss()

#     for epoch in range(epochs):
#         model.train()
#         optimizer.zero_grad()

#         node_emb = model(data.x, data.edge_index)
#         preds = model.predict_edge(node_emb, data.edge_index)

#         loss = loss_fn(preds, data.edge_attr)

#         loss.backward()
#         optimizer.step()

#         if epoch % 10 == 0:
#             print(f"Epoch {epoch} | Loss: {loss.item():.4f}")

#     # =========================
#     # 💾 SAVE MODEL
#     # =========================
#     torch.save(model.state_dict(), "ml_models/gnn_model.pth")
#     joblib.dump(encoder, "ml_models/drug_encoder.pkl")

#     print("✅ Model & encoder saved!")

# # =========================
# # 🔮 LOAD MODEL
# # =========================
# def load_trained_model():
#     df, encoder, num_nodes = load_data()
#     data = build_graph(df, num_nodes)

#     model = GNNModel(num_nodes).to(device)
#     model.load_state_dict(torch.load("ml_models/gnn_model.pth", map_location=device))
#     model.eval()

#     return model, encoder, data

# # =========================
# # 🔮 PREDICT RISK
# # =========================
# def predict_risk(drug_a, drug_b, model, encoder, data):
#     try:
#         id_a = encoder.transform([drug_a])[0]
#         id_b = encoder.transform([drug_b])[0]
#     except:
#         return "Drug not found"

#     edge = torch.tensor([[id_a], [id_b]], dtype=torch.long).to(device)

#     with torch.no_grad():
#         emb = model(data.x, data.edge_index)
#         pred = model.predict_edge(emb, edge)

#     return float(pred.item())

# # =========================
# # 📂 FHIR PARSER
# # =========================
# def extract_drugs_from_fhir(folder_path="data/fhir"):
#     drugs = []

#     for file in os.listdir(folder_path):
#         if file.endswith(".json"):
#             with open(os.path.join(folder_path, file)) as f:
#                 data = json.load(f)

#                 for entry in data.get("entry", []):
#                     resource = entry.get("resource", {})

#                     if resource.get("resourceType") == "MedicationRequest":
#                         med = resource.get("medicationCodeableConcept", {})
#                         text = med.get("text", "")

#                         drugs.append(text)

#     return drugs




import torch
import torch.nn as nn
import torch.nn.functional as F
import pandas as pd
import os
import json
from torch_geometric.data import Data
from torch_geometric.nn import GCNConv
from sklearn.preprocessing import LabelEncoder
import joblib

# =========================
# 🔧 DEVICE
# =========================
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


# =========================
# 📂 EXTRACT PAIRS FROM FHIR
# =========================
def extract_pairs_from_fhir(folder_path="data/fhir"):
    pairs = []

    for file in os.listdir(folder_path):
        if file.endswith(".json"):
            try:
                with open(os.path.join(folder_path, file), encoding="utf-8") as f:
                    data = json.load(f)

                drugs = []
                for entry in data.get("entry", []):
                    res = entry.get("resource", {})
                    if res.get("resourceType") == "MedicationRequest":
                        med = res.get("medicationCodeableConcept", {})
                        text = med.get("text", "")
                        if text:
                            drugs.append(text)

                # Create drug pairs
                for i in range(len(drugs)):
                    for j in range(i + 1, len(drugs)):
                        pairs.append((drugs[i], drugs[j]))

            except Exception as e:
                print(f"Skipping file {file}: {e}")

    return pairs


# =========================
# 📊 LOAD DATA
# =========================
def load_data():
    df = pd.read_csv("data/interactions.csv")

    # Rename CSV columns
    df.rename(columns={
        "Drug 1": "drug1",
        "Drug 2": "drug2",
        "Interaction Description": "description"
    }, inplace=True)

    df = df.dropna()

    # Default severity for CSV
    df["severity"] = "moderate"

    # 🔥 ADD JSON DATA
    json_pairs = extract_pairs_from_fhir("data/fhir")

    if len(json_pairs) > 0:
        json_df = pd.DataFrame(json_pairs, columns=["drug1", "drug2"])
        json_df["severity"] = "low"  # weak signal
        df = pd.concat([df, json_df], ignore_index=True)

    # Encode drugs
    encoder = LabelEncoder()
    all_drugs = pd.concat([df["drug1"], df["drug2"]]).unique()
    encoder.fit(all_drugs)

    df["drug1_id"] = encoder.transform(df["drug1"])
    df["drug2_id"] = encoder.transform(df["drug2"])

    # Risk mapping
    severity_map = {
        "low": 0.3,
        "moderate": 0.6,
        "high": 0.9
    }

    df["risk"] = df["severity"].map(severity_map).fillna(0.5)

    return df, encoder, len(all_drugs)


# =========================
# 🔗 BUILD GRAPH
# =========================
def build_graph(df, num_nodes):
    edge_index = torch.tensor(
        [df["drug1_id"].values, df["drug2_id"].values],
        dtype=torch.long
    )

    edge_attr = torch.tensor(df["risk"].values, dtype=torch.float)

    x = torch.eye(num_nodes)

    data = Data(x=x, edge_index=edge_index, edge_attr=edge_attr)
    return data.to(device)


# =========================
# 🧠 GNN MODEL
# =========================
class GNNModel(nn.Module):
    def __init__(self, in_channels, hidden_channels=64):
        super().__init__()
        self.conv1 = GCNConv(in_channels, hidden_channels)
        self.conv2 = GCNConv(hidden_channels, hidden_channels)
        self.lin = nn.Linear(hidden_channels * 2, 1)

    def forward(self, x, edge_index):
        x = self.conv1(x, edge_index)
        x = F.relu(x)
        x = self.conv2(x, edge_index)
        return x

    def predict_edge(self, node_emb, edge_index):
        src = node_emb[edge_index[0]]
        dst = node_emb[edge_index[1]]
        out = torch.cat([src, dst], dim=1)
        return self.lin(out).squeeze()


# =========================
# 🏋️ TRAIN FUNCTION
# =========================
def train_model(epochs=70):
    print("🚀 Training started on:", device)

    df, encoder, num_nodes = load_data()
    data = build_graph(df, num_nodes)

    model = GNNModel(num_nodes).to(device)

    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    loss_fn = nn.MSELoss()

    for epoch in range(epochs):
        model.train()
        optimizer.zero_grad()

        node_emb = model(data.x, data.edge_index)
        preds = model.predict_edge(node_emb, data.edge_index)

        loss = loss_fn(preds, data.edge_attr)

        loss.backward()
        optimizer.step()

        if epoch % 10 == 0:
            print(f"Epoch {epoch} | Loss: {loss.item():.4f}")

    torch.save(model.state_dict(), "ml_models/gnn_model.pth")
    joblib.dump(encoder, "ml_models/drug_encoder.pkl")

    print("✅ Model & encoder saved!")


# =========================
# 🔮 LOAD MODEL
# =========================
def load_trained_model():
    df, encoder, num_nodes = load_data()
    data = build_graph(df, num_nodes)

    model = GNNModel(num_nodes).to(device)
    model.load_state_dict(torch.load("ml_models/gnn_model.pth", map_location=device))
    model.eval()

    return model, encoder, data


# =========================
# 🔮 PREDICT
# =========================
def predict_risk(drug_a, drug_b, model, encoder, data):
    try:
        id_a = encoder.transform([drug_a])[0]
        id_b = encoder.transform([drug_b])[0]
    except:
        return "Drug not found"

    edge = torch.tensor([[id_a], [id_b]], dtype=torch.long).to(device)

    with torch.no_grad():
        emb = model(data.x, data.edge_index)
        pred = model.predict_edge(emb, edge)

    return float(pred.item())


# =========================
# 📂 EXTRACT DRUG LIST
# =========================
def extract_drugs_from_fhir(folder_path="data/fhir"):
    drugs = []

    for file in os.listdir(folder_path):
        if file.endswith(".json"):
            try:
                with open(os.path.join(folder_path, file), encoding="utf-8") as f:
                    data = json.load(f)

                for entry in data.get("entry", []):
                    resource = entry.get("resource", {})

                    if resource.get("resourceType") == "MedicationRequest":
                        med = resource.get("medicationCodeableConcept", {})
                        text = med.get("text", "")

                        if text:
                            drugs.append(text)

            except Exception as e:
                print(f"Skipping file {file}: {e}")

    return drugs