import pandas as pd
df=pd.read_csv("data/processed/jobs_with_skills.csv")
df["extracted_skills"]=df["extracted_skills"].apply(eval)
print("Job Roles:")
print(df["job_title"].value_counts())
from collections import Counter
role_skill_results = []
for role in df["job_title"].unique():
    role_jobs=df[df["job_title"]==role]
    all_skills = []
    for skills_list in role_jobs["extracted_skills"]:
        all_skills.extend(skills_list)
        skill_counts =Counter(all_skills)
        total_jobs=len(role_jobs)
        for skill,count in skill_counts.items():
            percentage=(count/total_jobs)*100
            role_skill_results.append([role,
                                       skill,
                                       count,
                                       round(percentage,2)
                                       ])
            role_skill_df=pd.DataFrame(
                role_skill_results,columns=["job_title","skill","job_count","percentage"]
                                            )
            role_skill_df=role_skill_df.sort_values(["job_title","percentage"],ascending=[True,False])
            print("\nRole-wise skill Demand:")
            print(role_skill_df.head(20))
            role_skill_df.to_csv(
                "data/processed/role_skill_demand.csv",index=False
            )
            print("\nRole-wise skill analysis saved sucessfully")
                                       