CREATE DATABASE IF NOT EXISTS job_market_db;
Create TABLE jobs(
    job_id INT PRIMARY KEY,
    job_title VARCHAR(100),
    company VARCHAR(100),
    location VARCHAR(100),
    experience VARCHAR(50),
    salary INT,
    job_description TEXT);
USE job_market_db;
show Tables;
Create Table IF NOT EXISTS skills(
skill_id INT auto_increment primary key,
Skill_name varchar(100) UNIQUE NOT NULL
);
Show Tables;
Create Table IF NOT exists job_skills
(
job_id int,
skill_id int,
Primary key (job_id,skill_id),
Foreign key(job_id) REFERENCES jobs(job_id),
foreign key(skill_id) references skills(skill_id)
);
show tables;
Describe jobs;
Describe skills;
describe job_skills;
use job_market_db;
select count(*) as total_jobs
from jobs;
select * from jobs limit 5;
use job_market_db;
select count(*) as total_skills
From skills;
select * from skills;
use job_market_db;
select count(*) as total_relationships
From job_skills;
select j.job_title,
s.skill_name
From job_skills js join jobs j on js.job_id = j.job_id
join skills s on js.skill_id = s.skill_id
Limit 10;
select job_id,job_title From jobs limit 3;
select skill_id,skill_name from skills limit 5;
use job_market_db;
select s.skill_name,
count(js.job_id) as job_count
from job_skills js join skills s
on js.skill_id=s.skill_id
group by s.skill_id,s.skill_name order by job_count desc;
use job_market_db;
select j.job_title,
s.skill_name,
count(*) as job_count
from job_skills js
 join jobs j
on js.job_id = j.job_id
join skills s
on js.skill_id=s.skill_id
group by j.job_title,s.skill_name
order by j.job_title,job_count desc;
use job_market_db;
select job_title,
count(*) as job_count,
round(avg(salary),0) as average_salary,min(salary) as minimum_salary,max(salary) as maximum_salary
from jobs
group by job_title order by average_salary desc;
use job_market_db;
SELECT location,
       COUNT(*) AS job_count,
       ROUND(AVG(salary), 0) AS average_salary
FROM jobs
GROUP BY location
ORDER BY job_count DESC;

USE job_market_db;
SELECT s.skill_name, COUNT(js.job_id) AS job_count,
       ROUND(COUNT(js.job_id) * 100.0 / (SELECT COUNT(*) FROM jobs), 2) AS demand_percentage
FROM job_skills js
JOIN skills s ON js.skill_id = s.skill_id
GROUP BY s.skill_id, s.skill_name
ORDER BY demand_percentage DESC;


use job_market_db;
create or replace view skill_demand_analysis as
select s.skill_name,
count(js.job_id) as job_count,
Round(count(js.job_id)*100.0/(select count(*)from jobs),2)
as demand_percentage from job_skills js join skills s
on js.skill_id=s.skill_id
group by s.skill_id,s.skill_name;
select * from skill_demand_analysis
order by demand_percentage desc;
use job_market_db;
create or replace view role_skill_analysis as
select j.job_title,
s.skill_name,
count(*) as job_count from job_skills js
join jobs j on js.job_id=j.job_id
join skills s
on js.skill_id=s.skill_id
group by j.job_title,s.skill_name;
select * from role_skill_analysis;
use job_market_db;
create or replace view salary_analysis as 
select
job_title,count(*) as job_count,round(avg(salary),0)as average_salary,
min(salary) as minimum_salary,max(salary)as maximum_salary
from jobs group by job_title;
select* from salary_analysis order by average_salary desc;
USE job_market_db;

CREATE OR REPLACE VIEW location_analysis AS
SELECT
    location,
    COUNT(*) AS job_count,
    ROUND(AVG(salary), 0) AS average_salary
FROM jobs
GROUP BY location;
select * from location_analysis order by job_count desc;
use job_market_db;
create table if not exists career_categories(
category_id int auto_increment primary key,
category_name varchar(100) unique not null,
description text);
INSERT IGNORE INTO career_categories
(category_name, description)
VALUES
('Software Development', 'Design and develop software applications and systems.'),
('Web Development', 'Build websites and web applications.'),
('Mobile Development', 'Develop applications for Android, iOS and cross-platform devices.'),
('Data & Analytics', 'Analyze data and create insights for business and technical decisions.'),
('Artificial Intelligence & Machine Learning', 'Build AI, machine learning and intelligent systems.'),
('Cloud Computing', 'Design, manage and optimize cloud-based infrastructure and services.'),
('DevOps & Site Reliability', 'Automate software delivery, infrastructure and system reliability.'),
('Cybersecurity', 'Protect applications, systems, networks and data from security threats.'),
('Database & Data Engineering', 'Design, manage and build systems for storing and processing data.'),
('Software Testing & QA', 'Test software quality, reliability and performance.'),
('UI/UX & Product Design', 'Design user interfaces and user experiences for digital products.'),
('IT Infrastructure & Networking', 'Manage computer systems, networks and enterprise infrastructure.'),
('Blockchain & Web3', 'Develop decentralized applications and blockchain-based systems.'),
('Enterprise Applications', 'Develop and manage large-scale business applications and platforms.'),
('Architecture & Technical Leadership', 'Design large software systems and guide technical development.'),
('Product & Technical Management', 'Manage technology products, projects and development teams.'),
('Emerging Technologies', 'Explore and develop solutions using newer and rapidly evolving technologies.');
select * from career_categories;
use job_market_db;
create table if not exists career_roles(
role_id int auto_increment primary key,
category_id int not null,
role_name varchar(150) unique not null,
description text,
difficulty varchar(50),
foreign key(category_id) 
references career_categories(category_id));
INSERT IGNORE INTO career_roles
(category_id, role_name, description, difficulty)

SELECT category_id, 'Software Engineer',
'Design, develop and maintain software applications and systems.',
'Intermediate'
FROM career_categories WHERE category_name = 'Software Development'

UNION ALL
SELECT category_id, 'Python Developer',
'Develop applications, automation tools and backend systems using Python.',
'Beginner-Intermediate'
FROM career_categories WHERE category_name = 'Software Development'

UNION ALL
SELECT category_id, 'Java Developer',
'Build enterprise and backend applications using Java.',
'Intermediate'
FROM career_categories WHERE category_name = 'Software Development'

UNION ALL
SELECT category_id, 'C++ Developer',
'Develop high-performance applications and system software using C++.',
'Advanced'
FROM career_categories WHERE category_name = 'Software Development'

UNION ALL
SELECT category_id, 'Backend Developer',
'Build APIs, databases and server-side application logic.',
'Intermediate'
FROM career_categories WHERE category_name = 'Web Development'

UNION ALL
SELECT category_id, 'Frontend Developer',
'Build responsive and interactive web interfaces.',
'Beginner-Intermediate'
FROM career_categories WHERE category_name = 'Web Development'

UNION ALL
SELECT category_id, 'Full Stack Developer',
'Develop complete web applications across frontend and backend.',
'Intermediate'
FROM career_categories WHERE category_name = 'Web Development'

UNION ALL
SELECT category_id, 'Web Developer',
'Create and maintain modern websites and web applications.',
'Beginner-Intermediate'
FROM career_categories WHERE category_name = 'Web Development'

UNION ALL
SELECT category_id, 'React Developer',
'Build modern web interfaces using React.',
'Intermediate'
FROM career_categories WHERE category_name = 'Web Development'

UNION ALL
SELECT category_id, 'Angular Developer',
'Develop enterprise web applications using Angular.',
'Intermediate'
FROM career_categories WHERE category_name = 'Web Development'

UNION ALL
SELECT category_id, 'Android Developer',
'Develop mobile applications for Android devices.',
'Intermediate'
FROM career_categories WHERE category_name = 'Mobile Development'

UNION ALL
SELECT category_id, 'iOS Developer',
'Develop applications for Apple mobile devices.',
'Intermediate'
FROM career_categories WHERE category_name = 'Mobile Development'

UNION ALL
SELECT category_id, 'Flutter Developer',
'Build cross-platform mobile applications using Flutter.',
'Intermediate'
FROM career_categories WHERE category_name = 'Mobile Development'

UNION ALL
SELECT category_id, 'Data Analyst',
'Analyze data and create insights, reports and dashboards.',
'Beginner-Intermediate'
FROM career_categories WHERE category_name = 'Data & Analytics'

UNION ALL
SELECT category_id, 'Business Analyst',
'Analyze business requirements and support data-driven decisions.',
'Beginner-Intermediate'
FROM career_categories WHERE category_name = 'Data & Analytics'

UNION ALL
SELECT category_id, 'Data Scientist',
'Use statistics, programming and machine learning to solve data problems.',
'Advanced'
FROM career_categories WHERE category_name = 'Data & Analytics'

UNION ALL
SELECT category_id, 'Data Engineer',
'Build pipelines and systems for processing large-scale data.',
'Advanced'
FROM career_categories WHERE category_name = 'Database & Data Engineering'

UNION ALL
SELECT category_id, 'Machine Learning Engineer',
'Develop and deploy machine learning models and systems.',
'Advanced'
FROM career_categories WHERE category_name = 'Artificial Intelligence & Machine Learning'

UNION ALL
SELECT category_id, 'AI Engineer',
'Build applications using artificial intelligence technologies.',
'Advanced'
FROM career_categories WHERE category_name = 'Artificial Intelligence & Machine Learning'

UNION ALL
SELECT category_id, 'NLP Engineer',
'Develop systems that process and understand human language.',
'Advanced'
FROM career_categories WHERE category_name = 'Artificial Intelligence & Machine Learning'

UNION ALL
SELECT category_id, 'Computer Vision Engineer',
'Develop AI systems for image and video understanding.',
'Advanced'
FROM career_categories WHERE category_name = 'Artificial Intelligence & Machine Learning'

UNION ALL
SELECT category_id, 'Deep Learning Engineer',
'Develop neural-network-based AI systems.',
'Advanced'
FROM career_categories WHERE category_name = 'Artificial Intelligence & Machine Learning'

UNION ALL
SELECT category_id, 'Cloud Engineer',
'Design and manage cloud infrastructure and services.',
'Intermediate'
FROM career_categories WHERE category_name = 'Cloud Computing'

UNION ALL
SELECT category_id, 'Cloud Architect',
'Design scalable and secure cloud architectures.',
'Advanced'
FROM career_categories WHERE category_name = 'Cloud Computing'

UNION ALL
SELECT category_id, 'AWS Engineer',
'Build and manage applications and infrastructure on AWS.',
'Intermediate'
FROM career_categories WHERE category_name = 'Cloud Computing'

UNION ALL
SELECT category_id, 'Azure Engineer',
'Build and manage cloud solutions using Microsoft Azure.',
'Intermediate'
FROM career_categories WHERE category_name = 'Cloud Computing'

UNION ALL
SELECT category_id, 'DevOps Engineer',
'Automate software development, deployment and infrastructure.',
'Advanced'
FROM career_categories WHERE category_name = 'DevOps & Site Reliability'

UNION ALL
SELECT category_id, 'Site Reliability Engineer',
'Improve reliability, scalability and performance of software systems.',
'Advanced'
FROM career_categories WHERE category_name = 'DevOps & Site Reliability'

UNION ALL
SELECT category_id, 'Platform Engineer',
'Build internal platforms and developer infrastructure.',
'Advanced'
FROM career_categories WHERE category_name = 'DevOps & Site Reliability'

UNION ALL
SELECT category_id, 'Cybersecurity Analyst',
'Monitor systems and identify security threats.',
'Intermediate'
FROM career_categories WHERE category_name = 'Cybersecurity'

UNION ALL
SELECT category_id, 'Security Engineer',
'Design and implement technical security controls.',
'Advanced'
FROM career_categories WHERE category_name = 'Cybersecurity'

UNION ALL
SELECT category_id, 'Ethical Hacker',
'Identify vulnerabilities through authorized security testing.',
'Advanced'
FROM career_categories WHERE category_name = 'Cybersecurity'

UNION ALL
SELECT category_id, 'Penetration Tester',
'Test applications and systems for security vulnerabilities.',
'Advanced'
FROM career_categories WHERE category_name = 'Cybersecurity'

UNION ALL
SELECT category_id, 'Database Administrator',
'Manage database performance, security and availability.',
'Intermediate'
FROM career_categories WHERE category_name = 'Database & Data Engineering'

UNION ALL
SELECT category_id, 'SQL Developer',
'Develop database queries, procedures and data solutions.',
'Beginner-Intermediate'
FROM career_categories WHERE category_name = 'Database & Data Engineering'

UNION ALL
SELECT category_id, 'Database Engineer',
'Design and maintain scalable database systems.',
'Advanced'
FROM career_categories WHERE category_name = 'Database & Data Engineering'

UNION ALL
SELECT category_id, 'ETL Developer',
'Build processes for extracting, transforming and loading data.',
'Intermediate'
FROM career_categories WHERE category_name = 'Database & Data Engineering'

UNION ALL
SELECT category_id, 'QA Engineer',
'Test software applications and ensure product quality.',
'Beginner-Intermediate'
FROM career_categories WHERE category_name = 'Software Testing & QA'

UNION ALL
SELECT category_id, 'Automation Test Engineer',
'Automate software testing processes.',
'Intermediate'
FROM career_categories WHERE category_name = 'Software Testing & QA'

UNION ALL
SELECT category_id, 'Performance Test Engineer',
'Analyze and improve application performance.',
'Advanced'
FROM career_categories WHERE category_name = 'Software Testing & QA'

UNION ALL
SELECT category_id, 'UI Designer',
'Design user interfaces for digital applications.',
'Beginner-Intermediate'
FROM career_categories WHERE category_name = 'UI/UX & Product Design'

UNION ALL
SELECT category_id, 'UX Designer',
'Design user experiences and interaction flows.',
'Intermediate'
FROM career_categories WHERE category_name = 'UI/UX & Product Design'

UNION ALL
SELECT category_id, 'Product Designer',
'Design complete digital product experiences.',
'Intermediate'
FROM career_categories WHERE category_name = 'UI/UX & Product Design'

UNION ALL
SELECT category_id, 'Network Engineer',
'Design and maintain computer networks.',
'Intermediate'
FROM career_categories WHERE category_name = 'IT Infrastructure & Networking'

UNION ALL
SELECT category_id, 'System Administrator',
'Manage servers, operating systems and IT infrastructure.',
'Intermediate'
FROM career_categories WHERE category_name = 'IT Infrastructure & Networking'

UNION ALL
SELECT category_id, 'IT Support Engineer',
'Provide technical support and troubleshoot IT systems.',
'Beginner'
FROM career_categories WHERE category_name = 'IT Infrastructure & Networking'

UNION ALL
SELECT category_id, 'Blockchain Developer',
'Develop blockchain-based applications and systems.',
'Advanced'
FROM career_categories WHERE category_name = 'Blockchain & Web3'

UNION ALL
SELECT category_id, 'Smart Contract Developer',
'Develop decentralized applications and smart contracts.',
'Advanced'
FROM career_categories WHERE category_name = 'Blockchain & Web3'

UNION ALL
SELECT category_id, 'Solutions Architect',
'Design complete technical solutions for business requirements.',
'Advanced'
FROM career_categories WHERE category_name = 'Architecture & Technical Leadership'

UNION ALL
SELECT category_id, 'Software Architect',
'Design scalable software architectures and technical systems.',
'Advanced'
FROM career_categories WHERE category_name = 'Architecture & Technical Leadership'

UNION ALL
SELECT category_id, 'Technical Lead',
'Lead software development teams and technical decisions.',
'Advanced'
FROM career_categories WHERE category_name = 'Architecture & Technical Leadership'

UNION ALL
SELECT category_id, 'Product Manager',
'Manage product strategy, requirements and development priorities.',
'Intermediate'
FROM career_categories WHERE category_name = 'Product & Technical Management'

UNION ALL
SELECT category_id, 'Technical Product Manager',
'Manage technology products and coordinate technical teams.',
'Advanced'
FROM career_categories WHERE category_name = 'Product & Technical Management'

UNION ALL
SELECT category_id, 'Technical Project Manager',
'Plan and manage technology projects and delivery.',
'Intermediate'
FROM career_categories WHERE category_name = 'Product & Technical Management'

UNION ALL
SELECT category_id, 'RPA Developer',
'Build robotic process automation solutions.',
'Intermediate'
FROM career_categories WHERE category_name = 'Emerging Technologies'

UNION ALL
SELECT category_id, 'Prompt Engineer',
'Design and optimize prompts and AI workflows for generative AI systems.',
'Intermediate'
FROM career_categories WHERE category_name = 'Emerging Technologies'

UNION ALL
SELECT category_id, 'Generative AI Engineer',
'Build applications using generative AI and large language models.',
'Advanced'
FROM career_categories WHERE category_name = 'Emerging Technologies';
select count(*) as total_roles from career_roles;
select c.category_name,
count(r.role_id) as role_count from career_categories c
left join career_roles r on c.category_id=r.category_id
group by c.category_id,
c.category_name order by role_count desc;
use job_market_db;
create table if not exists career_role_skills(role_id int not null,
skill_id int not null,
importance varchar(30) default 'Required',
primary key(role_id,skill_id),
foreign key(role_id) references career_roles(role_id) on delete cascade,
foreign key(skill_id) references skills(skill_id) on delete cascade);
INSERT IGNORE INTO skills (skill_name)
VALUES
('Java'),
('C++'),
('JavaScript'),
('HTML'),
('CSS'),
('React'),
('Angular'),
('Flutter'),
('Android'),
('iOS'),
('Django'),
('GitHub'),
('Docker'),
('Kubernetes'),
('AWS'),
('Azure'),
('Linux'),
('Networking'),
('Cybersecurity'),
('Ethical Hacking'),
('Penetration Testing'),
('Selenium'),
('Software Testing'),
('Figma'),
('UI/UX'),
('Node.js'),
('TypeScript'),
('MongoDB'),
('PostgreSQL'),
('Oracle'),
('ETL'),
('Data Warehousing'),
('Apache Spark'),
('Hadoop'),
('Statistics'),
('Deep Learning'),
('Computer Vision'),
('Generative AI'),
('Large Language Models'),
('Prompt Engineering'),
('Blockchain'),
('Solidity'),
('System Design'),
('Microservices'),
('CI/CD'),
('Jenkins'),
('Terraform'),
('Ansible'),
('Agile'),
('Jira'),
('REST API');
select count(*) as total_skills from skills;
select skill_id,skill_name from skills order by skill_name;
USE job_market_db;

-- SOFTWARE DEVELOPMENT
INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Software Engineer'
AND s.skill_name IN ('Python','SQL','Git','GitHub','REST API','System Design');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Python Developer'
AND s.skill_name IN ('Python','SQL','Git','GitHub','REST API','Flask','Django');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Java Developer'
AND s.skill_name IN ('Java','SQL','Git','REST API','Spring');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'C++ Developer'
AND s.skill_name IN ('C++','Git','GitHub','System Design');

-- WEB DEVELOPMENT
INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Frontend Developer'
AND s.skill_name IN ('HTML','CSS','JavaScript','Git','GitHub','REST API');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'React Developer'
AND s.skill_name IN ('HTML','CSS','JavaScript','React','Git','REST API');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Angular Developer'
AND s.skill_name IN ('HTML','CSS','JavaScript','TypeScript','Angular','Git','REST API');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Full Stack Developer'
AND s.skill_name IN ('HTML','CSS','JavaScript','React','Node.js','SQL','Git','REST API');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Backend Developer'
AND s.skill_name IN ('Python','SQL','REST API','Git','GitHub','Docker','Linux');

-- DATA & ANALYTICS
INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Data Analyst'
AND s.skill_name IN ('Python','SQL','Excel','Power BI','Tableau','Pandas','NumPy','Statistics');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Business Analyst'
AND s.skill_name IN ('SQL','Excel','Power BI','Tableau','Statistics','Agile','Jira');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Data Scientist'
AND s.skill_name IN ('Python','SQL','Pandas','NumPy','Statistics','Machine Learning','TensorFlow');

-- AI / ML
INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Machine Learning Engineer'
AND s.skill_name IN ('Python','NumPy','Pandas','Machine Learning','TensorFlow','SQL','Git','Docker');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'AI Engineer'
AND s.skill_name IN ('Python','Machine Learning','Deep Learning','TensorFlow','Generative AI','SQL','Git');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'NLP Engineer'
AND s.skill_name IN ('Python','NLP','Machine Learning','Deep Learning','TensorFlow','Large Language Models');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Computer Vision Engineer'
AND s.skill_name IN ('Python','NumPy','Pandas','Machine Learning','Deep Learning','Computer Vision','TensorFlow');

-- CLOUD / DEVOPS
INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Cloud Engineer'
AND s.skill_name IN ('AWS','Linux','Networking','Docker','Kubernetes','Git','CI/CD');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Cloud Architect'
AND s.skill_name IN ('AWS','Azure','Linux','Networking','Docker','Kubernetes','Terraform','System Design');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'DevOps Engineer'
AND s.skill_name IN ('Linux','Git','Docker','Kubernetes','Jenkins','CI/CD','Terraform','AWS');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Site Reliability Engineer'
AND s.skill_name IN ('Linux','Python','Docker','Kubernetes','AWS','CI/CD','Terraform','System Design');

-- CYBERSECURITY
INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Cybersecurity Analyst'
AND s.skill_name IN ('Cybersecurity','Linux','Networking','Python','SQL');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Ethical Hacker'
AND s.skill_name IN ('Cybersecurity','Linux','Networking','Python','Ethical Hacking');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Penetration Tester'
AND s.skill_name IN ('Cybersecurity','Linux','Networking','Ethical Hacking','Penetration Testing','Python');

-- DATABASE
INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'SQL Developer'
AND s.skill_name IN ('SQL','MySQL','Python','Git');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Database Administrator'
AND s.skill_name IN ('SQL','Oracle','PostgreSQL','Linux','Database Management');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Data Engineer'
AND s.skill_name IN ('Python','SQL','Apache Spark','Hadoop','ETL','Data Warehousing','AWS');

-- TESTING
INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'QA Engineer'
AND s.skill_name IN ('Software Testing','SQL','Git','Python');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Automation Test Engineer'
AND s.skill_name IN ('Software Testing','Selenium','Python','Git','SQL');

-- UI/UX
INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'UI Designer'
AND s.skill_name IN ('Figma','UI/UX','HTML','CSS');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'UX Designer'
AND s.skill_name IN ('Figma','UI/UX');

-- NETWORKING
INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Network Engineer'
AND s.skill_name IN ('Networking','Linux','Cybersecurity');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'System Administrator'
AND s.skill_name IN ('Linux','Networking','AWS','Azure');

-- EMERGING AI
INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Prompt Engineer'
AND s.skill_name IN ('Prompt Engineering','Generative AI','Large Language Models','Python');

INSERT IGNORE INTO career_role_skills (role_id, skill_id, importance)
SELECT r.role_id, s.skill_id, 'Required'
FROM career_roles r
JOIN skills s ON 1 = 1
WHERE r.role_name = 'Generative AI Engineer'
AND s.skill_name IN ('Python','Generative AI','Large Language Models','Machine Learning','Deep Learning','Prompt Engineering');
select count(*) AS total_skill_connections from career_role_skills;
select r.role_name,count(crs.skill_id) as required_skills from career_roles r left join career_role_skills crs on r.role_id =crs.role_id
group by r.role_id,r.role_name
order by required_skills desc;
select skill_id,skill_name from skills order by skill_name;
USE job_market_db;

