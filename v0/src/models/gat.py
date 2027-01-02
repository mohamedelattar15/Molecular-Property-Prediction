"""Graph Attention Network (GAT)."""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GATConv, global_add_pool, global_max_pool, global_mean_pool

POOLING = {"mean": global_mean_pool, "sum": global_add_pool, "max": global_max_pool}


class GAT(nn.Module):
    def __init__(
        self,
        in_channels: int,
        hidden_channels: int = 64,
        out_channels: int = 1,
        num_layers: int = 3,
        heads: int = 4,
        dropout: float = 0.2,
        pooling: str = "mean",
    ) -> None:
        super().__init__()
        head_dim = hidden_channels // heads
        self.convs = nn.ModuleList(
            [
                GATConv(
                    in_channels if i == 0 else hidden_channels,
                    head_dim,
                    heads=heads,
                    concat=True,
                    dropout=dropout,
                )
                for i in range(num_layers)
            ]
        )
        self.bns = nn.ModuleList([nn.BatchNorm1d(hidden_channels) for _ in range(num_layers)])
        self.dropout = dropout
        self.pool = POOLING[pooling]
        self.head = nn.Sequential(
            nn.Linear(hidden_channels, hidden_channels // 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_channels // 2, out_channels),
        )

    def forward(self, x: torch.Tensor, edge_index: torch.Tensor, batch: torch.Tensor) -> torch.Tensor:
        for conv, bn in zip(self.convs, self.bns):
            x = F.elu(bn(conv(x, edge_index)))
            x = F.dropout(x, p=self.dropout, training=self.training)
        return self.head(self.pool(x, batch))
