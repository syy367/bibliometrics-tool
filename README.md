# 毕设-文献计量学软件

面向**毕业设计**的文献计量学（Bibliometrics）分析软件骨架。基于 **Python + Streamlit**，
覆盖文献计量分析全流程：**数据采集 → 数据清洗与存储 → 计量分析 → 可视化展示**。
结构清晰、模块解耦，便于后续按毕设需求逐步填充算法与界面。

---

## 技术栈

| 层 | 选型 | 说明 |
| --- | --- | --- |
| 应用框架 | Streamlit | 轻量 Web 交互界面，科研友好，适合答辩演示 |
| 数据处理 | pandas / numpy | 表格清洗、统计计算 |
| 可视化 | Plotly | 交互式图表（柱状/折线/网络） |
| 网络分析 | NetworkX | 共现网络、合作网络构建 |
| 配置 | PyYAML | `config/settings.yaml` 集中配置 |
| 存储 | SQLite（内置） | 清洗后文献数据持久化，无需额外服务 |
| 采集 | requests | PubMed E-utilities / Crossref API |

---

## 目录结构

```
毕设-文献计量学软件/
├── README.md                  # 项目说明
├── requirements.txt           # Python 依赖
├── pyproject.toml             # 项目元数据 / 打包配置
├── .gitignore
├── config/
│   └── settings.yaml          # 全局配置（路径/采集参数/分析参数）
├── data/
│   ├── raw/                   # 原始导入数据（WOS/Scopus/CNKI 导出）[不入库]
│   ├── processed/             # 清洗后数据 + SQLite 数据库 [不入库]
│   └── sample/                # 示例数据集（版本控制内）
├── docs/
│   └── architecture.md        # 架构与模块说明
├── scripts/
│   └── init_db.py             # 初始化 SQLite 数据库
├── src/bibliometrics/         # 核心包（src 布局，便于打包）
│   ├── config.py              # 配置加载（Settings）
│   ├── main.py                # Streamlit 入口（多页面导航）
│   ├── collection/            # 文献数据采集
│   │   ├── base.py            # 采集器基类 / 统一接口
│   │   ├── pubmed.py          # PubMed E-utilities 采集
│   │   ├── crossref.py        # Crossref API 采集
│   │   └── importers.py       # WOS/Scopus/CNKI CSV 导入
│   ├── cleaning/              # 数据清洗与存储
│   │   ├── cleaner.py         # 去重 / 标准化 / 字段解析
│   │   └── storage.py         # SQLite 读写
│   ├── analysis/              # 计量分析
│   │   ├── citation.py        # 被引分析 / 高被引 / h 指数
│   │   ├── cooccurrence.py    # 关键词共现矩阵
│   │   ├── collaboration.py   # 作者 / 机构合作分析
│   │   ├── trends.py          # 年度发文趋势 / 关键词趋势
│   │   └── network.py         # 共现 / 合作网络构建
│   ├── visualization/         # 可视化展示
│   │   ├── charts.py          # Plotly 图表（柱状/折线/饼图）
│   │   └── networks.py        # Plotly 网络图
│   └── utils/
│       └── io.py              # 文件读写辅助
├── tests/
│   └── test_cleaner.py        # 清洗模块单元测试
└── run.py                     # 启动入口（一键 streamlit run）
```

---

## 快速开始

```bash
# 1. 创建并激活虚拟环境（推荐）
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# 2. 安装依赖
pip install -r requirements.txt

# 3. 初始化数据库（可选，首次运行会自动创建）
python scripts/init_db.py

# 4. 启动软件
python run.py
# 或： streamlit run src/bibliometrics/main.py
```

浏览器打开提示的本地地址（默认 http://localhost:8501 ）即可使用。
首次进入可在「数据采集」页上传 `data/sample/sample_records.csv` 体验完整流程。

---

## 数据规范（核心字段）

| 字段 | 含义 |
| --- | --- |
| `title` | 题名 |
| `authors` | 作者（多作者用 `;` 分隔） |
| `year` | 发表年份 |
| `journal` | 来源期刊 |
| `keywords` | 关键词（多关键词用 `;` 分隔） |
| `citations` | 被引次数 |
| `doi` | DOI |
| `abstract` | 摘要 |
| `affiliations` | 机构（多机构用 `;` 分隔） |

---

## 后续扩展建议

- **采集**：补充 Scopus / CNKI API、Web of Science 导出解析、批量分页。
- **分析**：主题演化（LDA / 突变词）、文献耦合、耦合聚类、国家/机构合作地图。
- **可视化**：地理地图、时间轴、共被引聚类图（可引入 pyvis / matplotlib）。
- **工程**：用户系统（Django 化）、任务队列、导出报告（Word/PDF）。
