import pandas as pd

df_users = pd.read_csv(r'C:\Users\Alesia\Desktop\task4\data\DATA3\users.csv') 

df_users['address'] = df_users['address'].fillna('Unknown')
df_users['phone_clean'] = df_users['phone'].astype(str).str.replace(r'\D', '', regex=True)

email_map = df_users.groupby('email')['id'].min().to_dict()
df_users['temp_id'] = df_users['email'].map(email_map)

phone_map = df_users.groupby('phone_clean')['temp_id'].min().to_dict()
df_users['real_user_id'] = df_users['phone_clean'].map(phone_map)

print(f"Исходных записей: {len(df_users)}")
print(f"Реальных уникальных людей: {df_users['real_user_id'].nunique()}")

print("\nПример склейки нескольких профилей в один:")
print(df_users[df_users['name'] == 'Emory Lebsack'][['id', 'name', 'email', 'phone', 'real_user_id']])

df_users.to_csv('data/clean_users.csv', index=False)