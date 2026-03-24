
import pandas as pd

df = pd.read_csv('swiggy.csv')
print("original dataframe-:",df.shape)
df = df[['ID','Area', 'Restaurant','Price']]
print(df)
df.dropna(axis=1, how='all',inplace=True)
print("after cleaning-:",df.shape)
df.dropna(axis=0, how='all',inplace=True)
print("after cleaning-:",df.shape)
df.fillna(method='ffill', inplace=True)
print("after processing\n",df)
df.dropna(axis=0, how='any',inplace=True)
print("after cleaning rows-:",df.shape)
df.dropna(axis=1, how='any',inplace=True)
print("after cleaning columns-:",df.shape)
df.to_csv('Cleaned_swiggy.csv', index=False)
print("Cleaned data saved to 'Cleaned_swiggy.csv'")
df_no_nan_rows = df.dropna(axis=0, how='any')

# df_cleaned = df_no_nan_rows.dropna(axis=1, how='any')
# print("\nNaN values per column after cleaning:")
# print(df_cleaned.isnull().sum())
# print(df_cleaned.describe())







