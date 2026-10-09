
import pandas as pd
df=pd.read_csv("data/processed/cleaned_jobs.csv")
skills=[

    "python",
    "sql",
    "excel",
    "power bi",
    "tableau",
    "pandas",
    "Flask",
    "Django",
    "git",
    "rest api",
    "machine learning",
    "statistics",
    "tensorflow",
    "nlp",
    "numpy",
    "data analysis",
    "data visualization",
    "data mining",
    "HTML",
    "CSS",
    "JavaScript",
    
]
print("Number of skills:", len(skills))
print("Skills:", skills)
def extract_skills(description):
    description=str(description).lower()
    found_skills=[]
    for skill in skills:
      if skill.lower() in description:
                   found_skills.append(skill)
    return found_skills
df["extracted_skills"]=df["job_description"].apply(extract_skills)
print("\n sample skill extraction:")
print(df[["job_title","extracted_skills"]].head(10))
from collections import Counter
all_skills=[]
for skill_list in df["extracted_skills"]:
      all_skills.extend(skill_list)
      skill_demand = Counter(all_skills)
      print("\nMost In-Demand Skills:")
      for skill,count in skill_demand.most_common():
            print(skill,":",count)
df.to_csv( "data/processed/jobs_with_skills.csv",index=False
            )
skill_demand_df=pd.DataFrame(skill_demand.items(),
            columns=["skill","job_count"]
            )
skill_demand_df=skill_demand_df.sort_values(
      by="job_count",ascending=False
)
skill_demand_df.to_csv(
      "data/processed/skill_demand.csv",
      index=False
)
print("\nFiles saved successfully!")