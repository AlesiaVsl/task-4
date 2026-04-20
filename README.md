# Sales Dashboard (task-4)

A static BI-style dashboard that processes bookstore datasets (orders, users, books) and generates a visual HTML report with key business metrics.

## Features & Metrics
- **Top 5 days** by revenue
- **Unique users count** (with alias reconciliation)
- **Unique authors count**
- **Most popular author** by copies sold
- **Best buyer** profile and total spent
- **Daily revenue** interactive line chart (Plotly)

## Quick Start

### 1. Install dependencies
```bash
python -m venv .venv

# Activate on Windows:
.venv\Scripts\activate
# Activate on Mac/Linux:
source .venv/bin/activate

pip install pandas pyyaml pyarrow jinja2 plotly
```

### 2. Build the dashboard
```bash
python build.py
```

After running the command, open the generated `dist/index.html` file in any web browser to view the dashboard!
