import pandas as pd

print("=== ds_salaries.csv ===")
df1 = pd.read_csv('ds_salaries.csv')
print("Shape:", df1.shape)
print("Columns:", df1.columns.tolist())
print("Missing values:")
print(df1.isnull().sum())
print("Head:")
print(df1.head(2).to_string())

print("\n" + "="*40 + "\n")

print("=== ai_jobs_market_2025_2026.csv ===")
try:
    df2 = pd.read_csv('ai_jobs_market_2025_2026.csv')
    print("Shape:", df2.shape)
    print("Columns:", df2.columns.tolist())
    print("Missing values:")
    print(df2.isnull().sum())
    print("Head:")
    print(df2.head(2).to_string())
except Exception as e:
    print("Error reading second dataset:", e)
