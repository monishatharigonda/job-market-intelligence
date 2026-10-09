df.to_csv( "data/proceed/jobs_with_skills.csv",index=False
            )
            skill_demand_df=pd.DataFrame(skill_demand.iems(),
            columns=["skill","job_count"]
            )
skill_demand_df=skill_demand_df.sort_values(
      by="job_count",ascending=False
)
skill_demand_df.to_csv(
      "data/proceed/skill_demand.csv",
      index=False
)
print("\nFiles saved successfully!")