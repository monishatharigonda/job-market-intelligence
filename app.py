import os
from pathlib import Path

import pandas as pd
from flask import Flask, redirect, render_template, request, url_for

from database.db_connection import get_connection

PROJECT_DIR = Path(__file__).resolve().parent
app = Flask(__name__, template_folder="web")

# Load role-wise skill data
try:
    df = pd.read_csv(PROJECT_DIR / "data" / "processed" / "role_skill_demand.csv")
    roles = sorted(df["job_title"].unique())
except FileNotFoundError:
    df = pd.DataFrame(columns=["job_title", "skill"])
    roles = []

ROLE_SKILL_FALLBACKS = {
    "Software Development": (
        "Python", "Java", "C++", "SQL", "Git", "REST API", "System Design"
    ),
    "Web Development": (
        "HTML", "CSS", "JavaScript", "React", "Node.js", "TypeScript", "REST API"
    ),
    "Mobile Development": (
        "Android", "iOS", "Flutter", "Java", "JavaScript", "REST API"
    ),
    "Data & Analytics": (
        "Python", "SQL", "Excel", "Power BI", "Tableau", "Pandas", "NumPy", "Statistics"
    ),
    "Artificial Intelligence & Machine Learning": (
        "Python", "Machine Learning", "Deep Learning", "TensorFlow", "NLP",
        "Large Language Models"
    ),
    "Cloud Computing": (
        "AWS", "Azure", "Linux", "Docker", "Kubernetes", "Terraform"
    ),
    "DevOps & Site Reliability": (
        "Linux", "Python", "Docker", "Kubernetes", "CI/CD", "Jenkins", "Terraform"
    ),
    "Cybersecurity": (
        "Cybersecurity", "Linux", "Networking", "Python", "Ethical Hacking"
    ),
    "Database & Data Engineering": (
        "SQL", "PostgreSQL", "MongoDB", "Oracle", "ETL", "Data Warehousing",
        "Apache Spark"
    ),
    "Software Testing & QA": (
        "Software Testing", "Selenium", "Python", "Java", "JavaScript", "CI/CD"
    ),
    "UI/UX & Product Design": (
        "Figma", "UI/UX", "HTML", "CSS", "JavaScript"
    ),
    "IT Infrastructure & Networking": (
        "Linux", "Networking", "Cybersecurity", "Windows", "Python"
    ),
    "Blockchain & Web3": (
        "Blockchain", "Solidity", "JavaScript", "Python", "REST API"
    ),
    "Architecture & Technical Leadership": (
        "System Design", "Microservices", "REST API", "Docker", "AWS", "SQL"
    ),
    "Product & Technical Management": (
        "Agile", "Jira", "SQL", "Excel", "REST API"
    ),
    "Emerging Technologies": (
        "Generative AI", "Large Language Models", "Prompt Engineering", "Python"
    ),
}


def _suggested_skills(category_name, available_skills):
    available_by_name = {skill.casefold(): skill for skill in available_skills}
    return [
        available_by_name[name.casefold()]
        for name in ROLE_SKILL_FALLBACKS.get(category_name, ())
        if name.casefold() in available_by_name
    ]


def _default_role_guidance(role, skill_names):
    role_name = role["role_name"]
    skill_focus = ", ".join(skill_names[:4]) or "the core concepts and tools"
    technologies = ", ".join(skill_names[:5]) or "role-appropriate tools"

    roadmap = [
        {
            "step_number": 1,
            "step_title": "Build the foundations",
            "description": (
                f"Learn the core concepts for a {role_name}. Start with "
                f"{skill_focus}, then practice the fundamentals."
            ),
            "estimated_time": "2-3 weeks",
        },
        {
            "step_number": 2,
            "step_title": "Practice role-specific skills",
            "description": (
                f"Complete focused exercises using {skill_focus} and explain "
                "the decisions and trade-offs in your solutions."
            ),
            "estimated_time": "3-4 weeks",
        },
        {
            "step_number": 3,
            "step_title": "Build a portfolio project",
            "description": (
                f"Deliver an end-to-end project relevant to {role_name}; "
                "document its design, implementation, and results."
            ),
            "estimated_time": "3-5 weeks",
        },
        {
            "step_number": 4,
            "step_title": "Prepare for interviews",
            "description": (
                "Review core concepts, practice problem solving, and rehearse "
                "a clear walkthrough of your portfolio project."
            ),
            "estimated_time": "1-2 weeks",
        },
    ]

    projects = [
        {
            "project_name": f"{role_name} Portfolio Project",
            "description": (
                f"Design and build a complete project that demonstrates "
                f"the day-to-day work of a {role_name}."
            ),
            "difficulty": "Intermediate",
            "technologies": technologies,
        },
        {
            "project_name": f"{role_name} Production Case Study",
            "description": (
                "Extend a small working solution with testing, documentation, "
                "and a discussion of reliability and design trade-offs."
            ),
            "difficulty": "Advanced",
            "technologies": technologies,
        },
    ]

    interview_topics = [
        {
            "topic": f"{role_name} fundamentals",
            "description": (
                f"Review the essential concepts and tools used in {role_name} "
                f"work, including {skill_focus}."
            ),
        },
        {
            "topic": "Technical problem solving",
            "description": (
                "Practice explaining your approach, alternatives, edge cases, "
                "and trade-offs while solving technical problems."
            ),
        },
        {
            "topic": "Project and behavioral discussion",
            "description": (
                "Prepare concise examples of project decisions, challenges, "
                "collaboration, and measurable outcomes."
            ),
        },
    ]
    return roadmap, projects, interview_topics


def _get_market_stats(cursor, role_name):
    role_title_aliases = {
        "machine learning engineer": ["ML Engineer"],
        "ml engineer": ["Machine Learning Engineer"],
        "ai engineer": ["AI Engineer"],
        "data scientist": ["Data Scientist"],
        "data analyst": ["Data Analyst"],
        "business analyst": ["Business Analyst"],
        "backend developer": ["Backend Developer"],
        "python developer": ["Python Developer"],
    }

    job_titles = list(
        dict.fromkeys([role_name, *role_title_aliases.get(role_name.casefold(), [])])
    )

    if not job_titles:
        return None

    placeholders = ", ".join(["%s"] * len(job_titles))
    sql = f"""
        SELECT
            COUNT(*) AS job_count,
            ROUND(AVG(NULLIF(salary, 0)), 0) AS average_salary,
            MIN(NULLIF(salary, 0)) AS minimum_salary,
            MAX(NULLIF(salary, 0)) AS maximum_salary
        FROM jobs
        WHERE job_title IN ({placeholders})
          AND company <> %s
    """
    cursor.execute(sql, tuple(job_titles) + ("JobPath Demo Data",))
    return cursor.fetchone()


@app.route("/careers")
def careers():
    connection = get_connection()
    if connection is None:
        return "Database connection failed.", 500

    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT category_id, category_name, description
            FROM career_categories
            ORDER BY category_name
            """
        )
        categories = cursor.fetchall()
        return render_template("careers.html", categories=categories)
    finally:
        cursor.close()
        connection.close()


@app.route("/careers/<int:category_id>")
def category_roles(category_id):
    connection = get_connection()
    if connection is None:
        return "Database connection failed.", 500

    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT
                c.category_name,
                c.description AS category_description,
                r.role_id,
                r.role_name,
                r.description,
                r.difficulty
            FROM career_categories c
            JOIN career_roles r
                ON c.category_id = r.category_id
            WHERE c.category_id = %s
            ORDER BY r.role_name
            """,
            (category_id,),
        )
        roles_data = cursor.fetchall()

        if not roles_data:
            return "No roles found for this category."

        return render_template(
            "roles.html",
            category_name=roles_data[0]["category_name"],
            category_description=roles_data[0]["category_description"],
            roles=roles_data,
        )
    finally:
        cursor.close()
        connection.close()


@app.route("/role/<int:role_id>")
def role_details(role_id):
    connection = get_connection()
    if connection is None:
        return "Database connection failed.", 500

    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                r.role_id,
                r.role_name,
                r.description,
                r.difficulty,
                c.category_name
            FROM career_roles r
            JOIN career_categories c
                ON r.category_id = c.category_id
            WHERE r.role_id = %s
            """,
            (role_id,),
        )
        role = cursor.fetchone()

        if not role:
            return "Career role not found.", 404

        cursor.execute(
            """
            SELECT s.skill_name, crs.importance
            FROM career_role_skills crs
            JOIN skills s
                ON crs.skill_id = s.skill_id
            WHERE crs.role_id = %s
            ORDER BY s.skill_name
            """,
            (role_id,),
        )
        skills = cursor.fetchall()

        if not skills:
            cursor.execute("SELECT skill_name FROM skills ORDER BY skill_name")
            available_skills = [row["skill_name"] for row in cursor.fetchall()]
            skills = [
                {"skill_name": skill, "importance": "Suggested"}
                for skill in _suggested_skills(role["category_name"], available_skills)
            ]

        cursor.execute(
            """
            SELECT step_number, step_title, description, estimated_time
            FROM career_roadmaps
            WHERE role_id = %s
            ORDER BY step_number
            """,
            (role_id,),
        )
        roadmap = cursor.fetchall()

        cursor.execute(
            """
            SELECT project_name, description, difficulty, technologies
            FROM career_projects
            WHERE role_id = %s
            ORDER BY project_id
            """,
            (role_id,),
        )
        projects = cursor.fetchall()

        cursor.execute(
            """
            SELECT topic, description
            FROM interview_topics
            WHERE role_id = %s
            ORDER BY interview_id
            """,
            (role_id,),
        )
        interview_topics = cursor.fetchall()

        if not roadmap or not projects or not interview_topics:
            default_roadmap, default_projects, default_interview_topics = _default_role_guidance(
                role, [skill["skill_name"] for skill in skills]
            )
            roadmap = roadmap or default_roadmap
            projects = projects or default_projects
            interview_topics = interview_topics or default_interview_topics

        market = _get_market_stats(cursor, role["role_name"].strip())

        return render_template(
            "role_details.html",
            role=role,
            skills=skills,
            roadmap=roadmap,
            projects=projects,
            interview_topics=interview_topics,
            market=market,
        )
    except Exception:
        app.logger.exception("Error loading role details")
        return "Unable to load role details. Check the Render logs.", 500
    finally:
        if cursor is not None:
            cursor.close()
        connection.close()


@app.route("/skill-gap", methods=["GET", "POST"])
def skill_gap():
    connection = get_connection()
    if connection is None:
        return "Database connection failed.", 500

    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT role_id, role_name
            FROM career_roles
            ORDER BY role_name
            """
        )
        roles_list = cursor.fetchall()

        result = None
        selected_role_id = request.args.get("role_id", type=int)

        if request.method == "POST":
            # FIX: safe parsing instead of request.form["role_id"] (avoids 400/ValueError)
            role_id = request.form.get("role_id", type=int)
            if not role_id:
                return redirect(url_for("skill_gap"))
            selected_role_id = role_id
            student_input = request.form.get("skills", "")

            cursor.execute(
                """
                SELECT role_id, role_name
                FROM career_roles
                WHERE role_id = %s
                """,
                (role_id,),
            )
            selected_role = cursor.fetchone()

            # FIX: avoid TypeError when the role does not exist
            if not selected_role:
                return "Selected role not found.", 404

            cursor.execute(
                """
                SELECT s.skill_name
                FROM career_role_skills crs
                JOIN skills s
                    ON crs.skill_id = s.skill_id
                WHERE crs.role_id = %s
                ORDER BY s.skill_name
                """,
                (role_id,),
            )
            required_rows = cursor.fetchall()
            required_skills = [row["skill_name"] for row in required_rows]

            student_skills = {
                skill.strip().lower()
                for skill in student_input.split(",")
                if skill.strip()
            }

            matching_skills = [
                skill for skill in required_skills if skill.lower() in student_skills
            ]
            missing_skills = [
                skill for skill in required_skills if skill.lower() not in student_skills
            ]

            total_required = len(required_skills)
            if total_required > 0:
                match_percentage = (len(matching_skills) / total_required) * 100
            else:
                match_percentage = 0

            gap_percentage = 100 - match_percentage

            cursor.execute(
                """
                SELECT step_number, step_title, description, estimated_time
                FROM career_roadmaps
                WHERE role_id = %s
                ORDER BY step_number
                """,
                (role_id,),
            )
            roadmap = cursor.fetchall()

            cursor.execute(
                """
                SELECT skill_name, resource_type, resource_title, url, description
                FROM learning_resources
                WHERE role_id = %s
                ORDER BY skill_name
                """,
                (role_id,),
            )
            resources = cursor.fetchall()

            skill_score = match_percentage

            cursor.execute(
                """
                SELECT COUNT(*) AS project_count
                FROM career_projects
                WHERE role_id = %s
                """,
                (role_id,),
            )
            project_count = cursor.fetchone()["project_count"]
            project_score = min(project_count * 25, 100)

            cursor.execute(
                """
                SELECT COUNT(*) AS interview_count
                FROM interview_topics
                WHERE role_id = %s
                """,
                (role_id,),
            )
            interview_count = cursor.fetchone()["interview_count"]
            interview_score = min(interview_count * 15, 100)

            resource_count = len(resources)
            learning_score = min(resource_count * 15, 100)

            readiness_score = round(
                (skill_score * 0.50)
                + (project_score * 0.20)
                + (interview_score * 0.20)
                + (learning_score * 0.10)
            )

            if readiness_score >= 80:
                readiness_status = "🟢 Job Ready"
            elif readiness_score >= 60:
                readiness_status = "🟡 Almost Ready"
            elif readiness_score >= 40:
                readiness_status = "🟠 Developing"
            else:
                readiness_status = "🔴 Beginner"

            result = {
                "role": selected_role["role_name"],
                "required": required_skills,
                "matching": matching_skills,
                "missing": missing_skills,
                "match": round(match_percentage, 2),
                "gap": round(gap_percentage, 2),
                "roadmap": roadmap,
                "resources": resources,
                "readiness": readiness_score,
                "readiness_status": readiness_status,
                "skill_score": round(skill_score),
                "project_score": round(project_score),
                "interview_score": round(interview_score),
                "learning_score": round(learning_score),
            }

        return render_template(
            "skill_gap.html",
            roles=roles_list,
            result=result,
            selected_role_id=selected_role_id,
        )
    except Exception:
        app.logger.exception("Error in skill gap analyzer")
        return "Unable to run the skill gap analysis. Check the Render logs.", 500
    finally:
        cursor.close()
        connection.close()


@app.route("/market")
def market_dashboard():
    connection = get_connection()
    if connection is None:
        return "Database connection failed.", 500

    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT
                COUNT(*) AS total_jobs,
                ROUND(AVG(salary), 0) AS average_salary,
                MIN(salary) AS minimum_salary,
                MAX(salary) AS maximum_salary
            FROM jobs
            """
        )
        summary = cursor.fetchone()

        cursor.execute(
            """
            SELECT job_title, COUNT(*) AS job_count
            FROM jobs
            GROUP BY job_title
            ORDER BY job_count DESC
            """
        )
        jobs_by_role = cursor.fetchall()

        cursor.execute(
            """
            SELECT location, COUNT(*) AS job_count
            FROM jobs
            GROUP BY location
            ORDER BY job_count DESC
            """
        )
        jobs_by_location = cursor.fetchall()

        cursor.execute(
            """
            SELECT job_title, ROUND(AVG(salary), 0) AS average_salary
            FROM jobs
            GROUP BY job_title
            ORDER BY average_salary DESC
            """
        )
        salary_by_role = cursor.fetchall()

        cursor.execute(
            """
            SELECT s.skill_name, COUNT(js.job_id) AS demand_count
            FROM skills s
            JOIN job_skills js
                ON s.skill_id = js.skill_id
            GROUP BY s.skill_id, s.skill_name
            ORDER BY demand_count DESC
            LIMIT 10
            """
        )
        skill_demand = cursor.fetchall()

        return render_template(
            "market.html",
            summary=summary,
            jobs_by_role=jobs_by_role,
            jobs_by_location=jobs_by_location,
            salary_by_role=salary_by_role,
            skill_demand=skill_demand,
        )
    finally:
        cursor.close()
        connection.close()


@app.route("/home")
def personal_home():
    connection = get_connection()
    if connection is None:
        return "Database connection failed.", 500

    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT role_id, role_name
            FROM career_roles
            ORDER BY role_name
            """
        )
        roles_list = cursor.fetchall()
        return render_template("home.html", roles=roles_list)
    finally:
        cursor.close()
        connection.close()


@app.route("/")
def index():
    return redirect("/home")


@app.route("/progress", methods=["GET", "POST"])
def progress_tracker():
    connection = get_connection()
    if connection is None:
        return "Database connection failed.", 500

    cursor = connection.cursor(dictionary=True)
    try:
        if request.method == "POST":
            role_id = request.form.get("role_id", type=int)
            completed_ids = {
                int(x) for x in request.form.getlist("completed_tasks") if x.isdigit()
            }

            if role_id:
                cursor.execute(
                    "SELECT progress_id FROM personal_progress WHERE role_id = %s",
                    (role_id,),
                )
                existing_tasks = cursor.fetchall()

                for task in existing_tasks:
                    cursor.execute(
                        "UPDATE personal_progress SET is_completed = %s "
                        "WHERE progress_id = %s AND role_id = %s",
                        (
                            task["progress_id"] in completed_ids,
                            task["progress_id"],
                            role_id,
                        ),
                    )

                connection.commit()

            return redirect(url_for("progress_tracker", role_id=role_id))

        selected_role_id = request.args.get("role_id", type=int)

        cursor.execute(
            """
            SELECT role_id, role_name
            FROM career_roles
            ORDER BY role_name
            """
        )
        roles_list = cursor.fetchall()

        tasks = []
        selected_role_name = ""
        completed_count = 0
        total_count = 0
        progress_percentage = 0

        if selected_role_id:
            cursor.execute(
                """
                SELECT role_name
                FROM career_roles
                WHERE role_id = %s
                """,
                (selected_role_id,),
            )
            selected_role = cursor.fetchone()

            if selected_role:
                selected_role_name = selected_role["role_name"]

                cursor.execute(
                    """
                    SELECT COUNT(*) AS task_count
                    FROM personal_progress
                    WHERE role_id = %s
                    """,
                    (selected_role_id,),
                )
                count = cursor.fetchone()["task_count"]

                if count == 0:
                    default_tasks = [
                        "Learn the required skills",
                        "Complete a portfolio project",
                        "Practice interview questions",
                        "Prepare my resume",
                        "Apply for relevant jobs or internships",
                    ]

                    for task_name in default_tasks:
                        cursor.execute(
                            """
                            INSERT IGNORE INTO personal_progress
                                (role_id, task_name, is_completed)
                            VALUES (%s, %s, FALSE)
                            """,
                            (selected_role_id, task_name),
                        )

                    connection.commit()

                cursor.execute(
                    """
                    SELECT progress_id, task_name, is_completed
                    FROM personal_progress
                    WHERE role_id = %s
                    ORDER BY progress_id
                    """,
                    (selected_role_id,),
                )
                tasks = cursor.fetchall()

                total_count = len(tasks)
                completed_count = sum(1 for task in tasks if task["is_completed"])

                if total_count:
                    progress_percentage = round(completed_count / total_count * 100)

        return render_template(
            "progress.html",
            roles=roles_list,
            tasks=tasks,
            selected_role_id=selected_role_id,
            selected_role_name=selected_role_name,
            completed_count=completed_count,
            total_count=total_count,
            progress_percentage=progress_percentage,
        )
    except Exception:
        # Logs the real cause (missing table/column, template error, etc.) to Render logs
        app.logger.exception("Error in progress tracker")
        try:
            connection.rollback()
        except Exception:
            pass
        return "Unable to load your career plan. Check the Render logs.", 500
    finally:
        cursor.close()
        connection.close()


@app.route("/progress/add", methods=["POST"])
def add_progress_task():
    role_id = request.form.get("role_id", type=int)
    task_name = request.form.get("task_name", "").strip()

    if not role_id or not task_name:
        return redirect(url_for("progress_tracker", role_id=role_id))

    connection = get_connection()
    if connection is None:
        return "Database connection failed.", 500

    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            INSERT IGNORE INTO personal_progress
                (role_id, task_name, is_completed)
            VALUES (%s, %s, FALSE)
            """,
            (role_id, task_name),
        )
        connection.commit()
    except Exception:
        app.logger.exception("Error adding progress task")
        try:
            connection.rollback()
        except Exception:
            pass
        return "Unable to add the task. Check the Render logs.", 500
    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("progress_tracker", role_id=role_id))


if __name__ == "__main__":
    # Local development only. On Render, gunicorn runs the app (e.g. `gunicorn app:app`).
    app.run(debug=os.environ.get("FLASK_DEBUG", "0") == "1")
