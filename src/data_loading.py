import pandas as pd
file_path="data/raw/job_postings.csv"
df=pd.read_csv(file_path)
print(df.head())
print("\ncolumns:")
print(df.columns)
print("\nShape:")
print(df.shape)