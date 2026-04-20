import pandas as pd
import plotly.graph_objects as go


def top_5_days(orders: pd.DataFrame) -> list[dict]:
    daily = (
        orders.dropna(subset=['date'])
        .groupby('date')['paid_price']
        .sum()
        .round(2)
        .sort_values(ascending=False)
        .head(5)
    )
    return [
        {"date": pd.Timestamp(d).strftime("%Y-%m-%d"), "revenue": float(r)}
        for d, r in daily.items()
    ]


def unique_users_count(users: pd.DataFrame) -> int:
    return int(users['cluster_id'].nunique())


def unique_author_sets_count(books: pd.DataFrame) -> int:
    return int(books['author_set'].nunique())


def top_authors(orders: pd.DataFrame, books: pd.DataFrame) -> dict:
    merged = orders.merge(
        books[['id', 'author_set']], left_on='book_id', right_on='id', how='left'
    )
    counts = (
        merged.dropna(subset=['author_set'])
        .groupby('author_set')['quantity']
        .sum()
        .sort_values(ascending=False)
    )
    if counts.empty:
        return {"authors": [], "sold": 0}
    top_count = int(counts.iloc[0])
    winners = counts[counts == top_count].index.tolist()
    return {"authors": winners, "sold": top_count}


def best_buyer(orders: pd.DataFrame, users: pd.DataFrame) -> dict:
    u = users[['id', 'cluster_id', 'name']].rename(columns={'id': 'user_id'})
    merged = orders.merge(u, on='user_id', how='left')
    totals = (
        merged.dropna(subset=['cluster_id'])
        .groupby('cluster_id')['paid_price']
        .sum()
        .sort_values(ascending=False)
    )
    if totals.empty:
        return {"ids": [], "name": None, "total": 0.0}

    top_cluster = totals.index[0]
    total = round(float(totals.iloc[0]), 2)
    ids = sorted(users.loc[users['cluster_id'] == top_cluster, 'id'].tolist())
    names = users.loc[users['cluster_id'] == top_cluster, 'name'].dropna().unique().tolist()
    return {"ids": ids, "name": names[0] if names else None, "aliases": names, "total": total}


def daily_revenue_chart(orders: pd.DataFrame, div_id: str) -> str:
    daily = (
        orders.dropna(subset=['date'])
        .groupby('date')['paid_price']
        .sum()
        .sort_index()
    )

    fig = go.Figure(
        go.Scatter(
            x=list(daily.index),
            y=[float(v) for v in daily.values],
            mode='lines',
            line=dict(color='#0d6efd', width=1.5),
            fill='tozeroy',
            fillcolor='rgba(13, 110, 253, 0.15)',
            hovertemplate='%{x|%Y-%m-%d}<br>$%{y:,.2f}<extra></extra>',
            name='Revenue',
        )
    )
    fig.update_layout(
        title='Daily Revenue',
        xaxis_title='Date',
        yaxis_title='Revenue (USD)',
        margin=dict(l=40, r=20, t=50, b=40),
        height=380,
        hovermode='x unified',
        plot_bgcolor='white',
        xaxis=dict(showgrid=True, gridcolor='#eef0f3'),
        yaxis=dict(showgrid=True, gridcolor='#eef0f3'),
    )
    return fig.to_html(
        full_html=False,
        include_plotlyjs=False,
        div_id=div_id,
        config={'displaylogo': False, 'responsive': True},
    )
