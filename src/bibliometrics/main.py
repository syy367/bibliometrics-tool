"""Streamlit 入口：多页面导航（概览 / 采集 / 清洗存储 / 分析 / 可视化）。"""
from __future__ import annotations

import sys
from pathlib import Path

# 将 src 加入 sys.path，使未 pip install 时也能直接运行
ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from collections import Counter

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from bibliometrics.config import get_settings  # noqa: E402
from bibliometrics.cleaning.cleaner import clean_dataframe  # noqa: E402
from bibliometrics.cleaning.storage import (  # noqa: E402
    init_db,
    load_dataframe,
    save_records,
)
from bibliometrics.collection.importers import import_csv  # noqa: E402
from bibliometrics.analysis import citation, cooccurrence, collaboration, trends  # noqa: E402
from bibliometrics.analysis.mechanism import add_mechanism_terms, mechanism_cooccurrence  # noqa: E402
from bibliometrics.analysis.network import cooccurrence_graph, graph_from_matrix  # noqa: E402
from bibliometrics.visualization.charts import bar_top, line_trend  # noqa: E402
from bibliometrics.visualization.networks import plot_graph  # noqa: E402
from bibliometrics.utils.io import load_sample  # noqa: E402


def main():
    s = get_settings()
    st.set_page_config(page_title=s.page_title, layout=s.layout)
    st.sidebar.title("文献计量学分析软件")
    page = st.sidebar.radio(
        "导航", ["概览", "数据采集", "数据清洗与存储", "计量分析", "可视化展示", "机制词分析"]
    )

    if page == "概览":
        overview(s)
    elif page == "数据采集":
        collect_page()
    elif page == "数据清洗与存储":
        clean_page()
    elif page == "计量分析":
        analyze_page()
    elif page == "可视化展示":
        viz_page()
    elif page == "机制词分析":
        mechanism_page()


def overview(s):
    st.header("项目概览")
    st.write(f"**项目**：{s.project_name}  v{s.version}")
    st.write(s.description or "面向毕业设计的文献计量学分析软件骨架。")
    init_db()
    try:
        df = load_dataframe()
        st.metric("已入库文献", len(df))
    except Exception:
        st.info("尚无数据，请前往「数据采集」页导入示例数据。")


def collect_page():
    st.header("文献数据采集")
    st.write("支持导入 PubMed / WOS / Scopus / CNKI 导出的 CSV，或加载内置示例数据。")
    uploaded = st.file_uploader("上传文献 CSV", type=["csv"])
    if uploaded is not None:
        df = import_csv(uploaded)
        st.write("预览：", df.head())
        if st.button("导入并入库"):
            cleaned = clean_dataframe(df)
            n = save_records(cleaned)
            st.success(f"已导入 {n} 条记录。")
    if st.button("加载示例数据"):
        df = load_sample()
        save_records(df)
        st.success(f"示例数据已入库：{len(df)} 条。")
    if st.button("加载机制词示例数据（英文）"):
        s = get_settings()
        df = import_csv(s.sample_data_dir / "sample_pubmed_en.csv")
        n = save_records(clean_dataframe(df))
        st.success(f"示例数据已入库：{n} 条（适合机制词分析演示）。")


def clean_page():
    st.header("数据清洗与存储")
    df = load_dataframe()
    if df.empty:
        st.warning("暂无数据，请先到「数据采集」页导入。")
        return
    st.write("原始记录数：", len(df))
    cleaned = clean_dataframe(df)
    st.write("清洗后记录数：", len(cleaned))
    st.dataframe(cleaned.head(20))
    if st.button("覆盖保存清洗结果"):
        save_records(cleaned)
        st.success("已保存清洗结果。")


def analyze_page():
    st.header("计量分析")
    df = load_dataframe()
    if df.empty:
        st.warning("暂无数据，请先到「数据采集」页导入。")
        return
    df = clean_dataframe(df)
    st.subheader("高频关键词")
    st.dataframe(cooccurrence.top_keywords(df, get_settings().top_n))
    st.subheader("高被引文献")
    st.dataframe(citation.top_cited(df, get_settings().top_n))
    st.subheader("年度发文趋势")
    st.dataframe(trends.publications_per_year(df, get_settings().min_year))
    st.subheader("h 指数")
    st.write(citation.h_index(df))


def viz_page():
    st.header("可视化展示")
    df = load_dataframe()
    if df.empty:
        st.warning("暂无数据，请先到「数据采集」页导入。")
        return
    s = get_settings()
    df = clean_dataframe(df)
    st.subheader("高频关键词 Top")
    st.plotly_chart(
        bar_top(cooccurrence.top_keywords(df, s.top_n), "keyword", "count", "高频关键词"),
        use_container_width=True,
    )
    st.subheader("年度发文趋势")
    st.plotly_chart(line_trend(trends.publications_per_year(df, s.min_year)), use_container_width=True)
    st.subheader("关键词共现网络")
    g = cooccurrence_graph(df, s.cooccurrence_threshold)
    st.plotly_chart(plot_graph(g), use_container_width=True)


def mechanism_page():
    st.header("机制词提取与共现分析")
    st.write("从 标题 + 摘要 中识别内置词典定义的机制概念，并绘制共现网络。")
    df = load_dataframe()
    if df.empty:
        st.warning("暂无数据，请先到「数据采集」页导入（建议使用 PubMed 导出 CSV）。")
        return
    s = get_settings()
    df = add_mechanism_terms(clean_dataframe(df))

    terms = Counter(
        t for kws in df["mechanism_terms"].str.split(";") for t in kws if t
    )
    st.subheader("Top 机制词")
    st.dataframe(
        pd.DataFrame(terms.most_common(s.top_n), columns=["mechanism", "count"])
    )

    st.subheader("机制词共现网络")
    top_terms = {t for t, _ in terms.most_common(s.top_n)}
    docs = df["mechanism_terms"].apply(
        lambda x: ";".join([t for t in x.split(";") if t in top_terms])
    )
    sub = df.assign(mechanism_terms=docs)
    th = st.slider(
        "共现阈值（边最少共现次数）",
        1, 5, max(1, s.cooccurrence_threshold),
        help="只显示共现次数不低于该值的词对连线。",
    )
    g = graph_from_matrix(mechanism_cooccurrence(sub), threshold=th)
    st.plotly_chart(plot_graph(g, title="机制词共现网络"), use_container_width=True)


if __name__ == "__main__":
    main()
