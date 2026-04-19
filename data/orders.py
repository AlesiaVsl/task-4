import pandas as pd
import re
import matplotlib.pyplot as plt


def clean_price(value):
    if pd.isna(value): return 0.0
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
            
        if is_eur: 
            price = price * 1.2
            
        return round(price, 2)
    except ValueError:
        return 0.0

df_parquet = pd.read_parquet(r'C:\Users\Alesia\Desktop\task4\data\DATA1\orders.parquet')


df_parquet['shipping'] = df_parquet['shipping'].fillna('Unknown')
df_parquet = df_parquet.drop_duplicates()

df_parquet['unit_price'] = df_parquet['unit_price'].apply(clean_price)

df_parquet['timestamp'] = df_parquet['timestamp'].str.replace('A.M.', 'AM', regex=False)
df_parquet['timestamp'] = df_parquet['timestamp'].str.replace('P.M.', 'PM', regex=False)
df_parquet['timestamp'] = df_parquet['timestamp'].str.replace(r'[;,]', ' ', regex=True)
df_parquet['timestamp'] = df_parquet['timestamp'].str.replace(r'\s+', ' ', regex=True).str.strip()

df_parquet['timestamp'] = pd.to_datetime(df_parquet['timestamp'], format='mixed', errors='coerce')
df_parquet['date'] = df_parquet['timestamp'].dt.date
df_parquet = df_parquet.drop(columns=['timestamp'])

df_parquet['paid_price'] = df_parquet['quantity'] * df_parquet['unit_price']

df_parquet['paid_price'] = df_parquet['paid_price'].round(2)



daily_revenue = df_parquet.groupby('date')['paid_price'].sum().reset_index()

top_5_days = daily_revenue.sort_values(by='paid_price', ascending=False).head(5)

print(top_5_days.to_string(index=False)) 
print(df_parquet.head(10))



daily_revenue = daily_revenue.sort_values(by='date')

plt.plot(daily_revenue['date'], daily_revenue['paid_price'])

plt.title('Daily Revenue')
plt.xlabel('Date')
plt.ylabel('Revenue')

#plt.show()

df_parquet.to_csv('data/clean_orders.csv', index=False)