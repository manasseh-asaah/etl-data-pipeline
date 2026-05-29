# 🔄 African Countries ETL Pipeline

![CI](https://github.com/manasseh-asaah/etl-data-pipeline/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A modular **Extract → Transform → Load (ETL)** pipeline that ingests live African country data from a public REST API, applies data quality transformations, loads the result into a **SQLite** database, and runs analytical **SQL** queries — all in a single command.

## 🏗️ Pipeline Architecture

```
REST Countries API
       │
       ▼
  [1] EXTRACT        fetch_countries()   — HTTP GET, error handling
       │
       ▼
  [2] TRANSFORM      transform()         — flatten JSON, compute density, cast types
       │
       ▼
  [3] VALIDATE       validate()          — data quality checks (nulls, types, ranges)
       │
       ▼
  [4] LOAD           load_to_sqlite()    — full-refresh into SQLite
       │
       ▼
  [5] QUERY          run_queries()       — 5 analytical SQL queries
       │
       ▼
  [6] EXPORT         export_csv()        — CSV for downstream use
```

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.10+ | Core language |
| `requests` | API extraction |
| `pandas` | Data transformation & quality checks |
| `sqlite3` | Embedded database (stdlib) |
| SQL | Analytical querying |

## 🚀 Getting Started

```bash
# Clone the repo
git clone https://github.com/manasseh-asaah/etl-data-pipeline.git
cd etl-data-pipeline

# Install dependencies
pip install -r requirements.txt

# Run the pipeline
python main.py
```

## 📁 Project Structure

```
etl-data-pipeline/
├── main.py              # Orchestrator — runs all 5 stages
├── config.py            # Centralised configuration
├── requirements.txt
├── pipeline/
│   ├── extract.py       # Stage 1: API extraction
│   ├── transform.py     # Stage 2 & 3: transformation + validation
│   └── load.py          # Stage 4–6: loading, querying, export
├── data/                # SQLite database (auto-created)
└── outputs/             # CSV export + pipeline log (auto-created)
```

## 📊 Analytical SQL Queries

| Query | Description |
|-------|-------------|
| `top_10_by_population` | Most populous African countries |
| `top_10_by_area` | Largest countries by land area |
| `highest_population_density` | Most densely populated countries |
| `population_by_subregion` | Aggregated population by sub-region |
| `landlocked_countries` | All landlocked countries ranked by population |

## 📄 Outputs

| File | Description |
|------|-------------|
| `data/africa_countries.db` | SQLite database with full dataset |
| `outputs/african_countries.csv` | CSV export for Excel / further analysis |
| `outputs/pipeline.log` | Timestamped run log |

## 💡 Key Concepts Demonstrated

- ETL pipeline design pattern
- REST API consumption and error handling
- Data flattening, type casting, and null handling
- Data quality validation framework
- SQL aggregation queries (GROUP BY, ORDER BY, LIMIT)
- Modular, single-responsibility Python modules

## 📄 License

MIT License
