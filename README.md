# Sales Dashboard (task-4)

Static HTML BI-style dashboard over three bookstore datasets (DATA1 / DATA2 / DATA3).
Each dataset contains orders, users and a book catalog; the pipeline cleans them,
computes metrics, and renders a single `dist/index.html` with one tab per dataset.

## Metrics produced per dataset

1. Top 5 days by revenue (`YYYY-MM-dd`)
2. Number of unique users (alias-reconciled)
3. Number of unique author sets
4. Most popular author(s) by copies sold
5. Best buyer — total spent and the array of all original user ids belonging to their aliases
6. Daily revenue line chart (interactive, Plotly)

## Prerequisites

- Python 3.10+ (tested on 3.12)
- Linux/macOS shell (instructions below use bash)

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pandas pyyaml pyarrow jinja2 plotly
```




## Project structure

```
task-4/
├── build.py                     # CLI + build_dashboard(folders) entry point
├── pipeline/
│   ├── __init__.py
│   ├── load.py                  # load_orders / load_users / load_books — read raw files
│   ├── clean.py                 # clean_orders / clean_users / clean_books + helpers
│   └── metrics.py               # top_5_days, unique_users_count, unique_author_sets_count,
│                                #   top_authors, best_buyer, daily_revenue_chart
├── templates/
│   └── dashboard.html           # Jinja2 + Bootstrap 5 (CDN), iterates over datasets
├── data/
│   ├── DATA1/
│   │   ├── orders.parquet       # columns: id, user_id, book_id, quantity,
│   │   │                        #          unit_price, timestamp, shipping
│   │   ├── users.csv            # columns: id, name, address, phone, email
│   │   └── books.yaml           # fields: :id, :title, :author, :genre, :publisher, :year
│   ├── DATA2/ (same layout)
│   └── DATA3/ (same layout)
├── dist/
│   └── index.html               # generated: three-tab dashboard
```

### Module responsibilities

| File | Purpose |
|------|---------|
| `pipeline/load.py` | Reads `orders.parquet`, `users.csv`, `books.yaml` from `data/{folder}/`. Returns raw DataFrames. |
| `pipeline/clean.py` | Price parsing (`€` → USD ×1.2, cents handling), timestamp normalization, phone digits-only, user alias reconciliation via union-find, author set normalization. |
| `pipeline/metrics.py` | All six metrics, plus `daily_revenue_chart` which returns an interactive Plotly `<div>` (plotly.js is loaded once from CDN in the template). |
| `templates/dashboard.html` | Single Bootstrap 5 template that iterates a `datasets` list; one tab and vertical content block per dataset. |
| `build.py` | Loads → cleans → computes → renders → writes `dist/index.html`. |

## Data cleaning rules

- **Orders**
  - Drop exact duplicates.
  - `shipping` NaN → `"Unknown"`.
  - `unit_price`: digits extracted from the raw string; `€` interpreted as EUR and multiplied by 1.2 (EUR→USD). The last 1–2 digits are treated as cents when multiple groups are present.
  - `timestamp`: `A.M./P.M.` normalized, stray `;,` stripped, parsed with `format='mixed'`; rows that fail to parse keep `date = NaT`.
  - `paid_price = quantity * unit_price` (rounded to 2 decimals).

- **Users** — alias reconciliation
  - `email`, `name`, `address` lowercased and stripped; `phone_clean` keeps digits only.
  - Assumption (from the task): two records belong to the same person if they match on **at least 3 of 4 fields** `(name, email, phone, address)`.
  - Implementation: for each 3-field subset, rows sharing all three are unioned together (union-find). Blank fields are excluded from a subset so they don't collapse unrelated users.
  - Each row gets a `cluster_id`; `unique_users = nunique(cluster_id)`.

- **Books**
  - YAML field names have a leading `:` — stripped on load.
  - `author_set`: author string split on `,`, trimmed, sorted, rejoined. Single-author books are still a "set" of one.

## Extending

- Add a new dataset: drop the folder into `data/DATA4/` and call `build.py DATA1 DATA2 DATA3 DATA4` (or add it to the `DATASETS` tuple in `build.py`).
- Add a new metric: implement a pure function in `pipeline/metrics.py`, add it to the context dict in `build.py::build_context`, and reference it in the template.
