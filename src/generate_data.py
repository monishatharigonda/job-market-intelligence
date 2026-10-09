import pandas as pd
import numpy as np

np.random.seed(42)

jobs = [
    ("Data Analyst", ["Python", "SQL", "Excel", "Power BI", "Tableau", "Pandas"]),
    ("Python Developer", ["Python", "Django", "Flask", "SQL", "Git", "REST API"]),
    ("Data Scientist", ["Python", "SQL", "Pandas", "NumPy", "Machine Learning", "Statistics"]),
    ("ML Engineer", ["Python", "Machine Learning", "NumPy", "Pandas", "TensorFlow", "SQL"]),
    ("Backend Developer", ["Python", "Flask", "Django", "SQL", "REST API", "Git"]),
    ("Business Analyst", ["SQL", "Excel", "Power BI", "Tableau", "Statistics"]),
    ("AI Engineer", ["Python", "Machine Learning", "NLP", "TensorFlow", "NumPy", "SQL"])
]

companies = ["TechCorp", "DataWorks", "InnoSoft", "CloudTech", "NextGen", "InfoSys"]
locations = ["Hyderabad", "Bangalore", "Chennai", "Pune", "Mumbai", "Delhi"]

rows = []

for job_id in range(1, 501):

    role, skills = jobs[np.random.randint(len(jobs))]

    selected_skills = np.random.choice(
        skills,
        size=np.random.randint(4, len(skills) + 1),
        replace=False
    )

    description = (
        f"We are looking for a {role} with skills in "
        + ", ".join(selected_skills)
        + "."
    )

    rows.append([
        job_id,
        role,
        np.random.choice(companies),
        np.random.choice(locations),
        np.random.choice(["0-2 years", "1-3 years", "2-4 years"]),
        np.random.choice([400000, 500000, 600000, 700000, 800000, 1000000]),
        description
    ])

df = pd.DataFrame(rows, columns=[
    "job_id",
    "job_title",
    "company",
    "location",
    "experience",
    "salary",
    "job_description"
])

df.to_csv("data/raw/job_postings.csv", index=False)

print("Dataset created successfully!")
print("Number of jobs:", len(df))
print(df.head())