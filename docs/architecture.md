# 毕设-文献计量学软件 · 架构与模块说明

## 1. 总体架构

```
                ┌──────────────────────────────────────────┐
   用户输入 ──▶ │            Streamlit (main.py)            │ ◀── 浏览器
                │  概览 / 采集 / 清洗存储 / 分析 / 可视化     │
                └───────────────┬──────────────────────────┘
                                │ 调用
        ┌───────────┬───────────┼───────────┬───────────────┐
        ▼           ▼           ▼           ▼               ▼
   collection   cleaning     analysis   visualization    utils
    (采集)      (清洗存储)    (分析)      (可视化)       (IO 辅助)
        │           │           │           │
        └──────────▶│◀──────────┘───────────┘
                SQLite (data/processed/bibliometrics.db)
```

各模块仅通过清晰的 Python 函数接口耦合，便于单测与替换实现。

## 2. 模块职责

### collection（文献数据采集）
- `base.py`：`BaseCollector` 抽象基类，定义 `search()` / `fetch()` 统一接口与字段归一化。
- `pubmed.py`：基于 NCBI E-utilities（esearch + efetch）按检索式采集题录。
- `crossref.py`：基于 Crossref REST API 按关键词/DOI 采集。
- `importers.py`：解析 Web of Science / Scopus / CNKI 导出的 CSV，映射为统一字段。

### cleaning（数据清洗与存储）
- `cleaner.py`：作者/关键词拆分标准化、年份校正、缺失值处理、去重。
- `storage.py`：SQLite 建表、批量写入、读取为 DataFrame。

### analysis（计量分析）
- `citation.py`：高被引文献、被引年代分布、h 指数。
- `cooccurrence.py`：关键词共现矩阵。
- `collaboration.py`：作者 / 机构合作频次。
- `trends.py`：年度发文趋势、关键词年度趋势。
- `network.py`：由共现/合作数据构建 NetworkX 图对象。

### visualization（可视化展示）
- `charts.py`：Plotly 柱状图（高频词/高被引）、折线图（趋势）、饼图。
- `networks.py`：基于 NetworkX + Plotly 的力导向网络图。

## 3. 配置
全部可调参数集中在 `config/settings.yaml`，由 `src/bibliometrics/config.py` 加载为
`Settings` 对象，模块内通过 `from bibliometrics.config import get_settings` 读取。

## 4. 扩展约定
- 新增数据源：在 `collection/` 下继承 `BaseCollector` 实现 `search()`。
- 新增分析：在 `analysis/` 下新增模块，函数输入/输出优先使用 `pandas.DataFrame`。
- 新增图表：在 `visualization/` 下返回 Plotly `figure`，由 `main.py` 渲染。
- 命名：模块/函数一律 `snake_case`，类名 `PascalCase`，中文文档用 Markdown。
