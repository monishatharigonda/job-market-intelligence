import pandas as pd
df=pd.read_csv("data/raw/job_postings.csv")
print("Dataset Shape:",df.shape)
print("\nFirst 5 rows of the dataset:")
print(df.head())
print("\nColumns in the dataset:")
print(df.info())
print("\nMissing Values:")
print(df.isnull().sum())
print("\nDuplicate Rows:")
print(df.duplicated().sum())
print("\n Job Roles:")
print(df["job_title"].value_counts())
print("\n Locations:")
print(df["location"].value_counts())
# Remove duplicate rows
df = df.drop_duplicates()

# Remove rows with missing important information
df = df.dropna(subset=["job_title", "job_description"])

# Clean text columns
df["job_title"] = df["job_title"].str.strip()
df["company"] = df["company"].str.strip()
df["location"] = df["location"].str.strip()
df["job_description"] = df["job_description"].str.strip()

# Save cleaned dataset
df.to_csv("data/processed/cleaned_jobs.csv", index=False)

print("\nCleaning completed!")
print("Final shape:", df.shape)
print("Cleaned file saved successfully.")