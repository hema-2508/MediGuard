import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GCNConv


class GNNModel(nn.Module):
    """
    Drug-Drug Interaction Graph Neural Network
    Edge-level risk prediction model
    """

    def __init__(self, feature_dim=32, hidden_dim=64, dropout=0.30):
        super(GNNModel, self).__init__()

        self.feature_dim = feature_dim
        self.hidden_dim = hidden_dim
        self.dropout_rate = dropout

        # Graph Layers
        self.conv1 = GCNConv(feature_dim, hidden_dim)
        self.conv2 = GCNConv(hidden_dim, hidden_dim)

        # Edge Prediction Head
        self.fc1 = nn.Linear(hidden_dim * 2, hidden_dim)
        self.fc2 = nn.Linear(hidden_dim, 1)

        self.dropout = nn.Dropout(dropout)

    def forward(self, x, edge_index):
        """
        Build node embeddings
        """

        x = self.conv1(x, edge_index)
        x = F.relu(x)
        x = self.dropout(x)

        x = self.conv2(x, edge_index)
        x = F.relu(x)

        return x

    def predict_edge(self, node_embeddings, edge_index):
        """
        Predict risk score for each drug pair
        """

        src = node_embeddings[edge_index[0]]
        dst = node_embeddings[edge_index[1]]

        pair_features = torch.cat([src, dst], dim=1)

        out = self.fc1(pair_features)
        out = F.relu(out)
        out = self.dropout(out)

        out = self.fc2(out)

        # Risk score between 0 and 1
        out = torch.sigmoid(out)

        return out.squeeze()

    def predict_pair(self, x, full_edge_index, drug_a_id, drug_b_id, device="cpu"):
        """
        Predict one pair directly
        """

        self.eval()

        with torch.no_grad():
            emb = self.forward(x, full_edge_index)

            pair_edge = torch.tensor(
                [[drug_a_id], [drug_b_id]],
                dtype=torch.long
            ).to(device)

            score = self.predict_edge(emb, pair_edge)

        return float(score.item())