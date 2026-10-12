import os
from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, redirect, render_template, request, url_for

from database.db_connection import get_connection

PROJECT_DIR = Path(__file__).resolve().parent
app = Flask(__name__, template_folder="web")

# Load role-wise skill data safely so the app can start in deployment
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


def _get_job_table_columns():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SHOW COLUMNS FROM jobs")
    rows = cursor.fetchall()
    cursor.close()
    connection.close()
    return {row["Field"] for row in rows}


@app.route("/jobs", methods=["GET"])
def jobs_list():
    columns = _get_job_table_columns()
    select_fields = ["job_id", "job_title", "location", "salary"]
    if "company" in columns:
        select_fields.insert(2, "company")
    if "description" in columns:
        select_fields.append("description")

    query = f"SELECT {', '.join(select_fields)} FROM jobs ORDER BY job_id DESC"

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(query)
    jobs = cursor.fetchall()
    cursor.close()
    connection.close()

    if request.args.get("format") == "json":
        return jsonify({"jobs": jobs})

    return render_template("jobs.html", jobs=jobs)


@app.route("/jobs/<int:job_id>", methods=["GET"])
def job_detail(job_id):
    columns = _get_job_table_columns()
    select_fields = ["job_id", "job_title", "location", "salary"]
    if "company" in columns:
        select_fields.insert(2, "company")
    if "description" in columns:
        select_fields.append("description")

    query = f"SELECT {', '.join(select_fields)} FROM jobs WHERE job_id = %s"

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(query, (job_id,))
    job = cursor.fetchone()
    cursor.close()
    connection.close()

    if not job:
        return jsonify({"error": "Job not found"}), 404

    if request.args.get("format") == "json":
        return jsonify({"job": job})

    return render_template("job_detail.html", job=job)


@app.route("/jobs/add", methods=["GET", "POST"])
def job_add():
    if request.method == "GET":
        return jsonify({
            "message": "Use POST to add a job posting.",
            "required_fields": ["job_title", "location", "salary"],
            "optional_fields": ["company", "description"]
        })

    data = request.form or request.get_json(silent=True) or {}
    job_title = (data.get("job_title") or "").strip()
    location = (data.get("location") or "").strip()
    salary = data.get("salary")
    company = (data.get("company") or "").strip()
    description = (data.get("description") or "").strip()

    if not job_title or not location:
        return jsonify({"error": "job_title and location are required"}), 400

    columns = _get_job_table_columns()
    insert_columns = ["job_title", "location"]
    values = [job_title, location]

    if "salary" in columns:
        insert_columns.append("salary")
        values.append(salary if salary not in (None, "") else None)
    if "company" in columns:
        insert_columns.append("company")
        values.append(company or None)
    if "description" in columns:
        insert_columns.append("description")
        values.append(description or None)

    placeholders = ", ".join(["%s"] * len(values))
    sql = f"INSERT INTO jobs ({', '.join(insert_columns)}) VALUES ({placeholders})"

    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(sql, tuple(values))
        connection.commit()
        new_id = cursor.lastrowid
    finally:
        cursor.close()
        connection.close()

    return jsonify({
        "message": "Job posting created successfully",
        "job_id": new_id,
        "job_title": job_title,
        "location": location
    }), 201


@app.route("/skill-gap", methods=["GET", "POST"])
def skill_gap():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT role_id, role_name
        FROM career_roles
        ORDER BY role_name
    """)
    roles = cursor.fetchall()

    result = None
    selected_role_id = request.args.get("role_id", type=int)

    if request.method == "POST":
        role_id = request.form.get("role_id", type=int)
        selected_role_id = role_id
        student_input = request.form.get("skills", "")

        if role_id is None:
            cursor.close()
            connection.close()
            return render_template("skill_gap.html", roles=roles, result=None, selected_role_id=None)

        cursor.execute("""
            SELECT role_id, role_name
            FROM career_roles
            WHERE role_id = %s
        """, (role_id,))
        selected_role = cursor.fetchone()

        cursor.execute("""
            SELECT s.skill_name
            FROM career_role_skills crs
            JOIN skills s
                ON crs.skill_id = s.skill_id
            WHERE crs.role_id = %s
            ORDER BY s.skill_name
        """, (role_id,))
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
        match_percentage = (len(matching_skills) / total_required * 100) if total_required else 0
        gap_percentage = 100 - match_percentage

        cursor.execute("""
            SELECT step_number, step_title, description, estimated_time
            FROM career_roadmaps
            WHERE role_id = %s
            ORDER BY step_number
        """, (role_id,))
        roadmap = cursor.fetchall()

        cursor.execute("""
            SELECT skill_name, resource_type, resource_title, url, description
            FROM learning_resources
            WHERE role_id = %s
            ORDER BY skill_name
        """, (role_id,))
        resources = cursor.fetchall()

        skill_score = match_percentage

        cursor.execute("""
            SELECT COUNT(*) AS project_count
            FROM career_projects
            WHERE role_id = %s
        """, (role_id,))
        project_count = cursor.fetchone()["project_count"]
        project_score = min(project_count * 25, 100)

        cursor.execute("""
            SELECT COUNT(*) AS interview_count
            FROM interview_topics
            WHERE role_id = %s
        """, (role_id,))
        interview_count = cursor.fetchone()["interview_count"]
        interview_score = min(interview_count * 15, 100)

        learning_score = min(len(resources) * 15, 100)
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

    cursor.close()
    connection.close()

    return render_template(
        "skill_gap.html",
        roles=roles,
        result=result,
        selected_role_id=selected_role_id,
    )


@app.route("/careers")
def careers():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            category_id,
            category_name,
            description
        FROM career_categories
        ORDER BY category_name
    """)

    categories = cursor.fetchall()
    cursor.close()
    connection.close()
    return render_template("careers.html", categories=categories)


@app.route("/careers/<int:category_id>")
def category_roles(category_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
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
    """, (category_id,))

    roles = cursor.fetchall()
    cursor.close()
    connection.close()

    if not roles:
        return "No roles found for this category."

    return render_template(
        "roles.html",
        category_name=roles[0]["category_name"],
        category_description=roles[0]["category_description"],
        roles=roles,
    )


@app.route("/role/<int:role_id>")
def role_details(role_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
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
    """, (role_id,))

    role = cursor.fetchone()

    if not role:
        cursor.close()
        connection.close()
        return "Career role not found."

    cursor.execute("""
        SELECT
            s.skill_name,
            crs.importance
        FROM career_role_skills crs
        JOIN skills s
            ON crs.skill_id = s.skill_id
        WHERE crs.role_id = %s
        ORDER BY s.skill_name
    """, (role_id,))
    skills = cursor.fetchall()

    if not skills:
        cursor.execute("SELECT skill_name FROM skills ORDER BY skill_name")
        available_skills = [row["skill_name"] for row in cursor.fetchall()]
        skills = [
            {"skill_name": skill, "importance": "Suggested"}
            for skill in _suggested_skills(role["category_name"], available_skills)
        ]

    cursor.execute("""
        SELECT
            step_number,
            step_title,
            description,
            estimated_time
        FROM career_roadmaps
        WHERE role_id = %s
        ORDER BY step_number
    """, (role_id,))
    roadmap = cursor.fetchall()

    cursor.execute("""
        SELECT
            project_name,
            description,
            difficulty,
            technologies
        FROM career_projects
        WHERE role_id = %s
        ORDER BY project_id
    """, (role_id,))
    projects = cursor.fetchall()

    cursor.execute("""
        SELECT
            topic,
            description
        FROM interview_topics
        WHERE role_id = %s
        ORDER BY interview_id
    """, (role_id,))
    interview_topics = cursor.fetchall()

    if not roadmap or not projects or not interview_topics:
        default_roadmap, default_projects, default_interview_topics = _default_role_guidance(
            role, [skill["skill_name"] for skill in skills]
        )
        roadmap = roadmap or default_roadmap
        projects = projects or default_projects
        interview_topics = interview_topics or default_interview_topics

    role_name = role["role_name"].strip()
    role_keywords = {
        "software architect": ["Software Architect", "Solutions Architect", "Technical Architect"],
        "software engineer": ["Software Engineer", "Software Developer", "Application Developer"],
        "software developer": ["Software Developer", "Software Engineer", "Application Developer"],
        "python developer": ["Python Developer", "Python Engineer"],
        "java developer": ["Java Developer", "Java Engineer"],
        "data analyst": ["Data Analyst", "Business Data Analyst"],
        "data scientist": ["Data Scientist", "Data Science"],
        "machine learning engineer": ["Machine Learning Engineer", "ML Engineer", "Machine Learning"],
        "web developer": ["Web Developer", "Frontend Developer", "Backend Developer", "Full Stack Developer"],
        "c++ developer": ["C++ Developer", "C++ Engineer"],
    }
    job_titles = list(dict.fromkeys(role_keywords.get(role_name.casefold(), [role_name])))
    if not job_titles:
        job_titles = [role_name]

    job_title_placeholders = ", ".join(["%s"] * len(job_titles))
    cursor.execute(
        """
        SELECT
            COUNT(*) AS job_count,
            ROUND(AVG(salary), 0) AS average_salary,
            MIN(salary) AS minimum_salary,
            MAX(salary) AS maximum_salary
        FROM jobs
        WHERE job_title IN (""" + job_title_placeholders + """)
        """,
        tuple(job_titles),
    )
    market = cursor.fetchone()

    cursor.close()
    connection.close()
    return render_template(
        "role_details.html",
        role=role,
        skills=skills,
        roadmap=roadmap,
        projects=projects,
        interview_topics=interview_topics,
        market=market,
    )


@app.route("/market")
def market_dashboard():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            COUNT(*) AS total_jobs,
            ROUND(AVG(salary), 0) AS average_salary,
            MIN(salary) AS minimum_salary,
            MAX(salary) AS maximum_salary
        FROM jobs
    """)
    summary = cursor.fetchone()

    cursor.execute("""
        SELECT
            job_title,
            COUNT(*) AS job_count
        FROM jobs
        GROUP BY job_title
        ORDER BY job_count DESC
    """)
    jobs_by_role = cursor.fetchall()

    cursor.execute("""
        SELECT
            location,
            COUNT(*) AS job_count
        FROM jobs
        GROUP BY location
        ORDER BY job_count DESC
    """)
    jobs_by_location = cursor.fetchall()

    cursor.execute("""
        SELECT
            job_title,
            ROUND(AVG(salary), 0) AS average_salary
        FROM jobs
        GROUP BY job_title
        ORDER BY average_salary DESC
    """)
    salary_by_role = cursor.fetchall()

    cursor.execute("""
        SELECT
            s.skill_name,
            COUNT(js.job_id) AS demand_count
        FROM skills s
        JOIN job_skills js
            ON s.skill_id = js.skill_id
        GROUP BY s.skill_id, s.skill_name
        ORDER BY demand_count DESC
        LIMIT 10
    """)
    skill_demand = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "market.html",
        summary=summary,
        jobs_by_role=jobs_by_role,
        jobs_by_location=jobs_by_location,
        salary_by_role=salary_by_role,
        skill_demand=skill_demand,
    )


@app.route("/home")
def personal_home():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("""
        SELECT role_id, role_name
        FROM career_roles
        ORDER BY role_name
    """)
    roles = cursor.fetchall()
    cursor.close()
    connection.close()
    return render_template("home.html", roles=roles)


@app.route("/")
def index():
    return redirect("/home")


@app.route("/progress", methods=["GET", "POST"])
def progress_tracker():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        role_id = request.form.get("role_id", type=int)
        completed_ids = request.form.getlist("completed_tasks")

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
                        task["progress_id"] in [int(x) for x in completed_ids],
                        task["progress_id"],
                        role_id,
                    ),
                )

            connection.commit()

        cursor.close()
        connection.close()
        return redirect(url_for("progress_tracker", role_id=role_id))

    selected_role_id = request.args.get("role_id", type=int)

    cursor.execute("""
        SELECT role_id, role_name
        FROM career_roles
        ORDER BY role_name
    """)
    roles = cursor.fetchall()

    tasks = []
    selected_role_name = ""
    completed_count = 0
    total_count = 0
    progress_percentage = 0

    if selected_role_id:
        cursor.execute("""
            SELECT role_name
            FROM career_roles
            WHERE role_id = %s
        """, (selected_role_id,))
        selected_role = cursor.fetchone()

        if selected_role:
            selected_role_name = selected_role["role_name"]

            cursor.execute("""
                SELECT COUNT(*) AS task_count
                FROM personal_progress
                WHERE role_id = %s
            """, (selected_role_id,))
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

            cursor.execute("""
                SELECT progress_id, task_name, is_completed
                FROM personal_progress
                WHERE role_id = %s
                ORDER BY progress_id
            """, (selected_role_id,))
            tasks = cursor.fetchall()

            total_count = len(tasks)
            completed_count = sum(1 for task in tasks if task["is_completed"])

            if total_count:
                progress_percentage = round((completed_count / total_count) * 100)

    cursor.close()
    connection.close()

    return render_template(
        "progress.html",
        roles=roles,
        tasks=tasks,
        selected_role_id=selected_role_id,
        selected_role_name=selected_role_name,
        completed_count=completed_count,
        total_count=total_count,
        progress_percentage=progress_percentage,
    )


@app.route("/progress/add", methods=["POST"])
def add_progress_task():
    role_id = request.form.get("role_id", type=int)
    task_name = request.form.get("task_name", "").strip()

    if not role_id or not task_name:
        return redirect(url_for("progress_tracker", role_id=role_id))

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT IGNORE INTO personal_progress
            (role_id, task_name, is_completed)
        VALUES (%s, %s, FALSE)
        """,
        (role_id, task_name),
    )

    connection.commit()
    cursor.close()
    connection.close()

    return redirect(url_for("progress_tracker", role_id=role_id))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=False)
