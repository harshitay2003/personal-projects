
import pandas as pd


# Try using a different encoding
df = pd.read_csv('orders_export.csv', encoding='latin1')  # or encoding='ISO-8859-1'

print("original dataframe-:",df.shape)
#Dropping certain features 
df = df[['Lineitem name', 'Created at', 'Lineitem quantity']]




df.to_csv('Cleaned_order_export.csv', index=False)
print("Cleaned data saved to 'Cleaned_order_export.csv'")
# df_no_nan_rows = df.dropna(axis=0, how='any')
