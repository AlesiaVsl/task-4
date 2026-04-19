import pandas as pd
import yaml

# Открываем файл
with open(r'C:\Users\Alesia\Desktop\task4\data\DATA1\books.yaml', encoding='utf-8') as file:
    books_data = yaml.safe_load(file)

df_books = pd.DataFrame(books_data)



df_books.columns = df_books.columns.str.replace(':', '')


df_books['publisher'] = df_books['publisher'].fillna('Unknown')
df_books['year'] = df_books['year'].fillna('Unknown')


df_books['year'] = pd.to_numeric(df_books['year'], errors='coerce')


df_books['year'] = df_books['year'].fillna(0).astype(int)


print("--- СТРУКТУРА ПОСЛЕ ЧИСТКИ ---")
print(df_books.info())

print("\n--- КНИГИ БЕЗ ГОДА (Год = 0) ---")
print(df_books[df_books['year'] == 0][['id', 'title', 'year']].head())

print(df_books.head())



def normalize_author_set(author_str):
    """Превращает любых соавторов в отсортированный алфавитный список"""
    if pd.isna(author_str):
        return "Unknown"
    
    
    authors_list = [name.strip() for name in str(author_str).split(',')]
    
    authors_list.sort()
    
    return ", ".join(authors_list)

print("\n--- ПОИСК УНИКАЛЬНЫХ НАБОРОВ АВТОРОВ ---")
df_books['author_set'] = df_books['author'].apply(normalize_author_set)

unique_sets = df_books['author_set'].nunique()

print(f"Всего строк с книгами: {len(df_books)}")
print(f"Уникальных наборов авторов: {unique_sets}")

print("\nПример (исходные авторы -> отсортированный набор):")
print(df_books[['author', 'author_set']].head())

df_books.to_csv('data/clean_books.csv', index=False)