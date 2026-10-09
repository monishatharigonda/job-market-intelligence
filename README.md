<<<<<<< HEAD
JobPath — Career Guidance & Job Readiness Platform

Overview

JobPath is a personal career-guidance web application designed to help students explore software careers, identify skill gaps, discover learning resources, and track their progress toward career goals.

Features

- Career Explorer: Browse software career categories and roles.
- Career Roadmaps: View required skills, projects, and interview topics.
- Skill Gap Analyzer: Compare existing skills with the requirements of a selected career.
- Learning Recommendations: Find resources to help develop missing skills.
- Job Market Dashboard: Explore sample job-posting and salary data.
- Personal Progress Tracker: Add tasks, mark them complete, and monitor progress.

Technology Stack

- Backend: Python, Flask
- Database: MySQL
- Data Analysis: Pandas, NumPy
- Frontend: HTML, CSS
- Visualization: Power BI / Tableau, with web-dashboard charts where implemented

Project Structure

- "app.py" — Flask application and routes
- "database/" — Database connection and data-loading scripts
- "data/" — Raw and processed job datasets
- "web/" — HTML templates
- "static/" — CSS stylesheets
- "requirements.txt" — Python dependencies

How to Run

1. Install Python and MySQL.

2. Create and configure the "job_market_db" database.

3. Update database credentials in "database/db_connection.py".

4. Install dependencies:
   
   "pip install -r requirements.txt"

5. Load the processed job data into MySQL:
   
   "python database/load_to_mysql.py"

   This loads job-skill links into the "job_skills" table used by the market dashboard and adds an index for role-title counts when needed. It does not delete existing rows.

6. Start the application:
   
   "python app.py"

7. Open "http://127.0.0.1:5000/" in your browser.

Role detail pages use saved roadmap, project, interview, and skill records when available. If one of those sections has no saved records, the page shows category-based skill suggestions and general role-specific preparation guidance without writing to or replacing database data. Job-posting counts reflect the titles present in the imported sample data; "ML Engineer" postings are also counted for "Machine Learning Engineer", while roles without matching postings are shown as zero with a sample-data notice.

Data Disclaimer

Job-posting data may be synthetic sample data. Market statistics should not be interpreted as live industry data unless a live data source is connected.

Project Goal

To help students make informed software-career choices and organize their skill development, project work, and interview preparation in one place.
=======
# job-market-intelligence
Job Market Intelligence and Skill Gap Analyzer
>>>>>>> f06309415abe12a71ee7812ba4af2b8b1708b1f9
