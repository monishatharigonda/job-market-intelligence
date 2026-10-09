import ast
from pathlib import Path

import pandas as pd
import mysql.connector

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="NewPassword@123",
)
cursor = connection.cursor()
cursor.execute("CREATE DATABASE IF NOT EXISTS job_market_db")
cursor.execute("USE job_market_db")

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS jobs (
        job_id INT PRIMARY KEY,
        job_title VARCHAR(255),
        company VARCHAR(255),
        location VARCHAR(255),
        experience VARCHAR(50),
        salary INT,
        job_description TEXT
    )
    """
)

cursor.execute("SHOW INDEX FROM jobs WHERE Key_name = %s", ("idx_jobs_job_title",))
if not cursor.fetchone():
    cursor.execute("CREATE INDEX idx_jobs_job_title ON jobs (job_title)")

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS skills (
        skill_id INT AUTO_INCREMENT PRIMARY KEY,
        skill_name VARCHAR(255) NOT NULL UNIQUE
    )
    """
)

cursor.execute(
    """
    CREATE TABLE IF NOT EXISTS job_skills (
        job_id INT NOT NULL,
        skill_id INT NOT NULL,
        PRIMARY KEY (job_id, skill_id),
        FOREIGN KEY (job_id) REFERENCES jobs(job_id),
        FOREIGN KEY (skill_id) REFERENCES skills(skill_id)
    )
    """
)

connection.commit()
print("Connected to MySQL successfully!")

# Load cleaned job data
df = pd.read_csv(DATA_DIR / "cleaned_jobs.csv")

job_query = """
INSERT IGNORE INTO jobs
(job_id, job_title, company, location, experience, salary, job_description)
VALUES (%s, %s, %s, %s, %s, %s, %s)
"""

for _, row in df.iterrows():
    cursor.execute(
        job_query,
        (
            int(row["job_id"]),
            str(row["job_title"]),
            str(row["company"]),
            str(row["location"]),
            str(row["experience"]),
            int(row["salary"]),
            str(row["job_description"]),
        ),
    )

connection.commit()
print("Jobs loaded successfully!")
print("Number of jobs:", len(df))

# Load skill demand data
skills_df = pd.read_csv(DATA_DIR / "skill_demand.csv")
skill_query = "INSERT IGNORE INTO skills (skill_name) VALUES (%s)"

for _, row in skills_df.iterrows():
    skill_name = str(row["skill"]).strip()
    if skill_name:
        cursor.execute(skill_query, (skill_name,))

connection.commit()
print("Skills loaded successfully!")
print("Number of skills:", len(skills_df))

# Load job-skill relationships
jobs_skills_df = pd.read_csv(DATA_DIR / "jobs_with_skills.csv")
relationship_query = """
INSERT IGNORE INTO job_skills (job_id, skill_id)
VALUES (%s, %s)
"""
relationship_count = 0

for _, row in jobs_skills_df.iterrows():
    job_id = int(row["job_id"])
    raw_skills = row["extracted_skills"]

    try:
        skills_list = ast.literal_eval(str(raw_skills)) if pd.notna(raw_skills) else []
    except (ValueError, SyntaxError):
        skills_list = []

    if not isinstance(skills_list, list):
        skills_list = [skills_list] if skills_list else []

    for skill in skills_list:
        skill_name = str(skill).strip()
        if not skill_name:
            continue

        cursor.execute("SELECT skill_id FROM skills WHERE skill_name = %s", (skill_name,))
        result = cursor.fetchone()
        if result:
            skill_id = int(result[0])
            cursor.execute(relationship_query, (job_id, skill_id))
            relationship_count+=1

connection.commit()
print("Job-skill relationships loaded successfully!")
print("Relationships processed:", relationship_count)

cursor.close()
connection.close()
