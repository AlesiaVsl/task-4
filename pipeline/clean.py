import re
from itertools import combinations

import pandas as pd

EUR_TO_USD = 1.2
USER_MATCH_FIELDS = ("name_norm", "email_norm", "phone_clean", "address_norm")


def clean_price(value) -> float:
    if pd.isna(value):
        return 0.0
    val_str = str(value).upper()
    is_eur = '€' in val_str

    nums = re.findall(r'\d+', val_str)
    if not nums:
        return 0.0

    try:
        if len(nums) == 1:
            price = float(nums[0])
        else:
            cents = nums[-1]
            integer_part = "".join(nums[:-1])
            price = float(f"{integer_part}.{cents}")
    except ValueError:
        return 0.0

    if is_eur:
        price *= EUR_TO_USD
    return round(price, 2)


def parse_timestamp(series: pd.Series) -> pd.Series:
    s = series.astype(str)
    s = s.str.replace('A.M.', 'AM', regex=False)
    s = s.str.replace('P.M.', 'PM', regex=False)
    s = s.str.replace(r'[;,]', ' ', regex=True)
    s = s.str.replace(r'\s+', ' ', regex=True).str.strip()
    return pd.to_datetime(s, format='mixed', errors='coerce')


def clean_orders(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates().copy()
    df['shipping'] = df['shipping'].fillna('Unknown')
    df['unit_price'] = df['unit_price'].apply(clean_price)
    df['timestamp'] = parse_timestamp(df['timestamp'])
    df['date'] = df['timestamp'].dt.date
    df['paid_price'] = (df['quantity'] * df['unit_price']).round(2)
    return df


def _norm_text(series: pd.Series) -> pd.Series:
    return series.fillna('').astype(str).str.strip().str.lower()


class _UnionFind:
    def __init__(self, items):
        self.parent = {i: i for i in items}

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[ra] = rb


def clean_users(df: pd.DataFrame) -> pd.DataFrame:
    """Reconcile alias rows: two users are the same person if they match on at
    least 3 of 4 fields (name, email, phone, address). Adds `cluster_id`."""
    df = df.copy()
    df['name_norm'] = _norm_text(df['name'])
    df['email_norm'] = _norm_text(df['email'])
    df['address_norm'] = _norm_text(df['address'])
    df['phone_clean'] = df['phone'].astype(str).str.replace(r'\D', '', regex=True)

    uf = _UnionFind(df['id'].tolist())

    for key_fields in combinations(USER_MATCH_FIELDS, 3):
        mask = pd.Series(True, index=df.index)
        for f in key_fields:
            mask &= df[f].astype(str).str.len() > 0
        sub = df.loc[mask, list(key_fields) + ['id']]
        for _, group in sub.groupby(list(key_fields), sort=False)['id']:
            ids = group.tolist()
            for other in ids[1:]:
                uf.union(ids[0], other)

    df['cluster_id'] = df['id'].map(uf.find)
    return df


def _normalize_authors(s) -> str:
    if pd.isna(s):
        return "Unknown"
    names = sorted(n.strip() for n in str(s).split(',') if n.strip())
    return ", ".join(names) if names else "Unknown"


def clean_books(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = df.columns.str.replace(':', '', regex=False)
    df['id'] = pd.to_numeric(df['id'], errors='coerce')
    df['author_set'] = df['author'].apply(_normalize_authors)
    return df
