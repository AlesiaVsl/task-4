from pathlib import Path

import pandas as pd
import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_ROOT = PROJECT_ROOT / "data"


def _folder_path(folder: str) -> Path:
    path = DATA_ROOT / folder
    if not path.is_dir():
        raise FileNotFoundError(f"Data folder not found: {path}")
    return path


def load_orders(folder: str) -> pd.DataFrame:
    return pd.read_parquet(_folder_path(folder) / "orders.parquet")


def load_users(folder: str) -> pd.DataFrame:
    return pd.read_csv(_folder_path(folder) / "users.csv")


def load_books(folder: str) -> pd.DataFrame:
    with open(_folder_path(folder) / "books.yaml", encoding="utf-8") as f:
        return pd.DataFrame(yaml.safe_load(f))
