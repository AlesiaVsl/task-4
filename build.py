import argparse
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from pipeline.clean import clean_books, clean_orders, clean_users
from pipeline.load import PROJECT_ROOT, load_books, load_orders, load_users
from pipeline.metrics import (
    best_buyer,
    daily_revenue_chart,
    top_5_days,
    top_authors,
    unique_author_sets_count,
    unique_users_count,
)

TEMPLATES_DIR = PROJECT_ROOT / "templates"
DEFAULT_OUT_DIR = PROJECT_ROOT / "dist"
DATASETS = ("DATA1", "DATA2", "DATA3")


def build_context(folder: str) -> dict:
    orders = clean_orders(load_orders(folder))
    users = clean_users(load_users(folder))
    books = clean_books(load_books(folder))
    return {
        "folder": folder,
        "top_days": top_5_days(orders),
        "unique_users": unique_users_count(users),
        "unique_author_sets": unique_author_sets_count(books),
        "top_authors": top_authors(orders, books),
        "best_buyer": best_buyer(orders, users),
        "chart": daily_revenue_chart(orders, div_id=f"chart-{folder}"),
    }


def build_dashboard(folders=DATASETS, out_dir: Path = DEFAULT_OUT_DIR) -> Path:
    datasets = [build_context(f) for f in folders]

    env = Environment(
        loader=FileSystemLoader(TEMPLATES_DIR),
        autoescape=select_autoescape(["html"]),
    )
    html = env.get_template("dashboard.html").render(datasets=datasets)

    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "index.html"
    out_path.write_text(html, encoding="utf-8")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the combined static HTML sales dashboard.")
    parser.add_argument(
        "folders",
        nargs="*",
        default=list(DATASETS),
        help="Data folder names under data/ (default: DATA1 DATA2 DATA3)",
    )
    args = parser.parse_args()

    out_path = build_dashboard(args.folders)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
