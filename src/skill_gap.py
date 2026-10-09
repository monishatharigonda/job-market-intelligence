import pandas as pd

# Load role-wise skill demand
df = pd.read_csv("data/processed/role_skill_demand.csv")

# Display available job roles
roles = df["job_title"].unique()

print("Available job roles:")
for role in roles:
    print("-", role)

# Ask for target role
target_role = input("\nEnter your target job role: ").strip()
role_match=next((role for role in roles if role.lower() == target_role.lower()), None)

if not role_match:
    print("Role not found. Please enter a valid job role.")
else:
    target_role=role_match

    # Get required skills
    required_skills = df[
        df["job_title"] == target_role
    ]["skill"].unique()

    print("\nSkills required for", target_role, ":")

    for skill in required_skills:
        print("-", skill)

    # Ask for student's skills
    student_input = input(
        "\nEnter your current skills (separated by commas): "
    )

    student_skills = list(set(skill.strip().lower() for skill in student_input.split(",") if skill.strip()))
        

    print("\nYour skills:")

    for skill in student_skills:
        print("-", skill)

    # Find missing skills
    missing_skills = [
        skill for skill in required_skills
        if skill.lower() not in  student_skills
    ]

    print("\nMissing skills:")

    if missing_skills:
        for skill in missing_skills:
            print("-", skill)
    else:
        print("You have all the required skills!")

    # Calculate skill gap percentage
    total_required = len(required_skills)
    total_missing = len(missing_skills)

    if total_required > 0:
        gap_percentage = (total_missing / total_required) * 100
    else:
        gap_percentage = 0

    print("\nSkill Gap:", round(gap_percentage, 2), "%")
    match_percentage = 100 - gap_percentage
    print("Skill Match:", round(match_percentage, 2), "%")
    # Load overall skill demand
    skill_demand = pd.read_csv(
        "data/processed/skill_demand.csv"
    )

    # Get demand for missing skills
    recommendations = skill_demand[
        skill_demand["skill"].isin(missing_skills)
    ].sort_values(
        by="job_count",
        ascending=False
    )

    print("\nRecommended skills to learn:")

    if not recommendations.empty:
        for _, row in recommendations.iterrows():
            print(
                "-", row["skill"],
                "| Required in", row["job_count"], "jobs"
            )
    else:
        print("No recommendations available.")

    # Calculate skill gap percentage
    total_required = len(required_skills)
    total_missing = len(missing_skills)

    if total_required > 0:
        gap_percentage = (total_missing / total_required) * 100
    else:
        gap_percentage = 0

    match_percentage = 100 - gap_percentage

    print("\nSkill Gap:", round(gap_percentage, 2), "%")
    print("Skill Match:", round(match_percentage, 2), "%")
    skill_demand=pd.read_csv("data/processed/skill_demand.csv")
    recommendations=skill_demand[skill_demand["skill"].isin(missing_skills)].sort_values(by="job_count",ascending=False)
    print("\nRecommended skills to learn:")
    if not recommendations.empty:
        for _,row in recommendations.iterrows():
            job_count=row["job_count"]
            if job_count>=300:
                priority = "HIGH"
            elif job_count>=150:
                priority="MEDIUM"
        else:
                priority="LOW"
                print(
                    "_",row["skill"],"| jobs:",job_count,"|priority:",
                priority
                )
    else:
        print("No recommendations available.")
        
