import pandas as pd
import re
import yaml

# --- 1. ФУНКЦИИ ОЧИСТКИ ---
def clean_price(v):
    if pd.isna(v): return 0.0
    s = str(v).upper().replace(' ', '')
    is_eur = '€' in s
    nums = re.findall(r'\d+', s)
    if not nums: return 0.0
    price = float(".".join(nums[:-1]) + "." + nums[-1]) if len(nums) > 1 and len(nums[-1]) <= 2 else float("".join(nums))
    if '¢' in s or 'CENT' in s: price /= 100.0
    return round(price * (1.2 if is_eur else 1), 2)

def normalize_authors(s):
    if pd.isna(s): return "Unknown"
    names = sorted([n.strip() for n in str(s).split(',')])
    return ", ".join(names)

# --- 2. ЗАГРУЗКА (Проверь пути к оригиналам!) ---
print("🚀 Загрузка оригинальных файлов...")
df_orders = pd.read_parquet(r'C:\Users\Alesia\Desktop\task4\data\DATA1\orders.parquet')
df_users = pd.read_csv(r'C:\Users\Alesia\Desktop\task4\data\DATA1\users.csv') # ТУТ ПРОВЕРЬ ПУТЬ!
with open(r'C:\Users\Alesia\Desktop\task4\data\DATA3\books.yaml', 'r', encoding='utf-8') as f:
    df_books = pd.DataFrame(yaml.safe_load(f))

# --- 3. ЧИСТКА НА ЛЕТУ ---
df_orders['unit_price'] = df_orders['unit_price'].apply(clean_price)
df_orders['paid_price'] = df_orders['quantity'] * df_orders['unit_price']

df_users.columns = df_users.columns.str.replace(':', '') # на случай если там двоеточия
df_users['phone_clean'] = df_users['phone'].astype(str).str.replace(r'\D', '', regex=True)
# Склейка реальных юзеров
u_map = df_users.groupby('email')['id'].min().to_dict()
df_users['real_id'] = df_users['email'].map(u_map)

df_books.columns = df_books.columns.str.replace(':', '')
df_books['author_set'] = df_books['author'].apply(normalize_authors)

# --- 4. ПОИСК МОСТИКА (ИСПРАВЛЕННЫЙ) ---

# Синхронизируем ID книг
df_orders['book_id'] = pd.to_numeric(df_orders['book_id'], errors='coerce')
df_books['id'] = pd.to_numeric(df_books['id'], errors='coerce')

# Склеиваем всё через 'left', чтобы данные НЕ пропадали
df_res = pd.merge(df_orders, df_users, left_on='user_id', right_on='id', how='left')
df_res = pd.merge(df_res, df_books, left_on='book_id', right_on='id', how='left', suffixes=('', '_book'))

print(f"Строк в итоговой витрине: {len(df_res)}")

# --- 5. ФИНАЛЬНЫЙ ОТЧЕТ (БЕЗОПАСНЫЙ) ---
print("\n" + "="*40)
print("🏆 ФИНАЛЬНЫЙ ОТЧЕТ 🏆")
print("="*40)

# 1. Реальные люди
print(f"1. Реальных людей: {df_users['real_id'].nunique()}")

# 2. Топ-покупатель
# Считаем сумму, убирая пустые имена
buyer_stats = df_res.dropna(subset=['name']).groupby(['real_id', 'name'])['paid_price'].sum()

if not buyer_stats.empty:
    top_b_id = buyer_stats.idxmax() # Вернет кортеж (real_id, name)
    print(f"2. Топ-покупатель: {top_b_id[1]}")
    print(f"   Потрачено: ${buyer_stats.max():.2f}")
else:
    print("2. Топ-покупатель: Не найден (проверьте колонку name)")

# 3. Топ-автор
author_stats = df_res.dropna(subset=['author_set']).groupby('author_set')['quantity'].sum()

if not author_stats.empty:
    print(f"3. Топ-автор: {author_stats.idxmax()}")
    print(f"   Продано: {int(author_stats.max())} шт.")
else:
    print("3. Топ-автор: Не найден (проверьте связь с книгами)")

print("="*40)