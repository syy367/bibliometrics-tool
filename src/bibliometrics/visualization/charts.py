"""Plotly 图表：高频词柱状、趋势折线等。"""
from __future__ import annotations

import plotly.express as px


def bar_top(df: pd.DataFrame, label_col: str, value_col: str, title: str = "", top_n: int = 20):
    """水平柱状图：label_col 为类别（y 轴），value_col 为数值（x 轴）。"""
    data = df.head(top_n) if len(df) > top_n else df
    fig = px.bar(data, x=value_col, y=label_col, title=title, orientation="h")
    fig.update_layout(yaxis=dict(autorange="reversed"), height=max(360, 28 * len(data)))
    return fig


def line_trend(df: pd.DataFrame, x: str = "year", y: str = "count", title: str = ""):
    """折线图：多用于年度趋势。"""
    fig = px.line(df, x=x, y=y, title=title, markers=True)
    return fig
