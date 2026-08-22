"""Plotly 网络图（基于 NetworkX 力导向布局）。"""
from __future__ import annotations

import networkx as nx
import plotly.graph_objects as go


def plot_graph(g: nx.Graph, title: str = "共现网络"):
    if g.number_of_nodes() == 0:
        fig = go.Figure()
        fig.update_layout(title=title)
        return fig

    pos = nx.spring_layout(g, seed=42)

    edge_x, edge_y = [], []
    for u, v in g.edges():
        x0, y0 = pos[u]
        x1, y1 = pos[v]
        edge_x += [x0, x1, None]
        edge_y += [y0, y1, None]
    edge_trace = go.Scatter(
        x=edge_x, y=edge_y, mode="lines",
        line=dict(width=0.5, color="#999"), hoverinfo="none",
    )

    node_x, node_y, node_text, node_size = [], [], [], []
    for n in g.nodes():
        x, y = pos[n]
        node_x.append(x)
        node_y.append(y)
        node_text.append(str(n))
        node_size.append(10 + 3 * g.degree(n))

    node_trace = go.Scatter(
        x=node_x, y=node_y, mode="markers+text", text=node_text,
        textposition="top center",
        marker=dict(size=node_size, color="#1f77b4", line=dict(width=0)),
        hoverinfo="text",
    )

    fig = go.Figure(data=[edge_trace, node_trace])
    fig.update_layout(
        title=title, showlegend=False,
        margin=dict(l=20, r=20, t=40, b=20),
    )
    return fig
