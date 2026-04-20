# Sales Dashboard

This is a Python script that analyzes bookstore data and generates an HTML dashboard.
It reads the raw data (orders, users, and books) from the `data/` folder, cleans it, calculates metrics, and creates an `index.html` file.

## How to run

First, create a virtual environment and install the required libraries:

```bash
python -m venv .venv

# On Windows:
.venv\Scripts\activate
# On Mac/Linux:
source .venv/bin/activate

pip install pandas pyyaml pyarrow jinja2 plotly
```

Then run the main script:

```bash
python build.py
```

After the script finishes, open the `dist/index.html` file in your browser to see the dashboard.

## Metrics

The dashboard calculates and shows:
1. Top 5 days by revenue
2. Number of unique users (we merge users with the same details)
3. Number of unique authors
4. Most popular author by copies sold
5. Best buyer and their total spent
6. Daily revenue chart (using Plotly)

## Project Structure

- `build.py` - main script to run the project
- `pipeline/` - contains python files to load data, clean it, and calculate the metrics
- `templates/dashboard.html` - HTML template for the dashboard
- `data/` - folders with the datasets
