"""Seed database with canonical skills, 15 realistic IT job roles, verified learning resources, and default admin."""
from __future__ import annotations

import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy.orm import joinedload  # noqa: E402

from app.ai_engine.embeddings.vector_store import role_vector_index  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.database.base import Base  # noqa: E402
from app.database.session import SessionLocal, engine  # noqa: E402
from app.models.job_role import JobRole, RoleSkill  # noqa: E402
from app.models.learning_resource import LearningResource  # noqa: E402
from app.models.skill import Skill  # noqa: E402
from app.models.user import User  # noqa: E402

# (skill_name, category, aliases)
SKILLS_SEED = [
    # Programming Languages
    ("Python", "Programming Languages", ["py", "python3"]),
    ("Java", "Programming Languages", ["core java", "java 17", "java 21", "jdk"]),
    ("JavaScript", "Programming Languages", ["js", "ecmascript", "es6"]),
    ("TypeScript", "Programming Languages", ["ts"]),
    ("SQL", "Programming Languages", ["structured query language", "t-sql", "pl/sql"]),
    ("C++", "Programming Languages", ["cpp", "c plus plus"]),
    ("C#", "Programming Languages", ["csharp", "c sharp"]),
    ("Go", "Programming Languages", ["golang"]),
    ("Bash", "Programming Languages", ["shell scripting", "shell", "sh"]),
    ("HTML/CSS", "Programming Languages", ["html", "css", "html5", "css3"]),
    # Frameworks and Technologies
    ("React", "Frameworks and Technologies", ["reactjs", "react.js"]),
    ("Next.js", "Frameworks and Technologies", ["nextjs"]),
    ("Angular", "Frameworks and Technologies", ["angularjs"]),
    ("Vue.js", "Frameworks and Technologies", ["vue", "vuejs"]),
    ("Tailwind CSS", "Frameworks and Technologies", ["tailwind", "tailwindcss"]),
    ("Node.js", "Frameworks and Technologies", ["node", "nodejs"]),
    ("Express.js", "Frameworks and Technologies", ["express", "expressjs"]),
    ("Spring Boot", "Frameworks and Technologies", ["springboot", "spring-boot"]),
    ("Spring Framework", "Frameworks and Technologies", ["spring", "spring mvc", "spring data jpa"]),
    ("Django", "Frameworks and Technologies", ["django rest framework", "drf"]),
    ("Flask", "Frameworks and Technologies", []),
    ("FastAPI", "Frameworks and Technologies", []),
    (".NET", "Frameworks and Technologies", ["dotnet", "asp.net", "asp.net core"]),
    ("REST APIs", "Frameworks and Technologies", ["rest", "rest api", "restful", "restful apis"]),
    ("GraphQL", "Frameworks and Technologies", []),
    ("PostgreSQL", "Frameworks and Technologies", ["pg", "postgres", "psql"]),
    ("MySQL", "Frameworks and Technologies", ["mysql db"]),
    ("MongoDB", "Frameworks and Technologies", ["mongo", "nosql"]),
    ("Redis", "Frameworks and Technologies", []),
    ("Docker", "Frameworks and Technologies", ["containerization", "containers"]),
    ("Kubernetes", "Frameworks and Technologies", ["k8s"]),
    ("Git", "Frameworks and Technologies", ["github", "gitlab", "version control"]),
    ("GitHub Actions", "Frameworks and Technologies", ["gh actions"]),
    ("Jenkins", "Frameworks and Technologies", []),
    ("Terraform", "Frameworks and Technologies", ["iac", "infrastructure as code"]),
    ("AWS", "Frameworks and Technologies", ["amazon web services", "ec2", "s3", "lambda"]),
    ("Azure", "Frameworks and Technologies", ["microsoft azure"]),
    ("Google Cloud Platform", "Frameworks and Technologies", ["gcp"]),
    ("Linux", "Frameworks and Technologies", ["ubuntu", "centos", "unix"]),
    ("Pandas", "Frameworks and Technologies", []),
    ("NumPy", "Frameworks and Technologies", ["numpy"]),
    ("scikit-learn", "Frameworks and Technologies", ["sklearn", "scikit learn"]),
    ("TensorFlow", "Frameworks and Technologies", ["tf", "tf2", "tensorflow 2"]),
    ("PyTorch", "Frameworks and Technologies", ["torch"]),
    ("Apache Spark", "Frameworks and Technologies", ["spark", "pyspark"]),
    ("Apache Airflow", "Frameworks and Technologies", ["airflow"]),
    ("Tableau", "Frameworks and Technologies", []),
    ("Power BI", "Frameworks and Technologies", ["powerbi"]),
    ("Kafka", "Frameworks and Technologies", ["apache kafka"]),
    ("JUnit", "Frameworks and Technologies", ["mockito"]),
    ("Pytest", "Frameworks and Technologies", []),
    ("SIEM", "Frameworks and Technologies", ["splunk", "qradar"]),
    # Technical Domains
    ("Machine Learning", "Technical Domains", ["ml"]),
    ("Deep Learning", "Technical Domains", ["dl", "neural networks"]),
    ("Natural Language Processing", "Technical Domains", ["nlp"]),
    ("Data Visualization", "Technical Domains", ["data viz", "charting"]),
    ("Data Warehousing", "Technical Domains", ["snowflake", "bigquery", "redshift"]),
    ("ETL Pipelines", "Technical Domains", ["etl", "elt", "data pipelines"]),
    ("Database Optimization", "Technical Domains", ["query optimization", "indexing", "db tuning"]),
    ("Cloud Computing", "Technical Domains", ["cloud architecture", "cloud"]),
    ("DevOps", "Technical Domains", ["sre", "site reliability"]),
    ("CI/CD", "Technical Domains", ["cicd", "continuous integration", "continuous delivery"]),
    ("Microservices", "Technical Domains", ["microservices architecture", "distributed systems"]),
    ("Cybersecurity", "Technical Domains", ["infosec", "information security"]),
    ("Network Security", "Technical Domains", ["firewalls", "ids", "ips"]),
    ("Penetration Testing", "Technical Domains", ["pentesting", "ethical hacking", "owasp"]),
    ("System Design", "Technical Domains", ["software architecture", "scalability"]),
    ("Statistics", "Technical Domains", ["statistical analysis", "probability", "a/b testing"]),
    ("MLOps", "Technical Domains", ["model deployment", "ml engineering"]),
    ("Data Structures & Algorithms", "Technical Domains", ["dsa", "algorithms", "data structures"]),
    ("Backup & Recovery", "Technical Domains", ["disaster recovery", "database administration"]),
    ("Monitoring & Observability", "Technical Domains", ["prometheus", "grafana"]),
]

# 15 realistic IT roles
ROLES_SEED = [
    {
        "role_title": "Java Developer",
        "domain": "Software Engineering",
        "experience_level": "Entry to Mid-Level",
        "description": "Designs, builds, and maintains scalable enterprise backend services using Java, Spring Boot, REST APIs, and relational databases.",
        "prerequisites": ["Object-oriented programming", "SQL fundamentals", "Version control with Git"],
        "required": [("Java", 2.0, True), ("Spring Boot", 1.8, True), ("SQL", 1.5, True), ("REST APIs", 1.6, False), ("Git", 1.0, False)],
        "preferred": [("Spring Framework", 1.2), ("PostgreSQL", 1.1), ("Docker", 1.1), ("JUnit", 1.0), ("Microservices", 1.3), ("CI/CD", 0.9)],
    },
    {
        "role_title": "Python Developer",
        "domain": "Software Engineering",
        "experience_level": "Entry to Mid-Level",
        "description": "Develops backend APIs, automation pipelines, and data-intensive services in Python using FastAPI, Django, or Flask.",
        "prerequisites": ["Python syntax & OOP", "HTTP and REST basics", "Database fundamentals"],
        "required": [("Python", 2.0, True), ("REST APIs", 1.5, True), ("SQL", 1.4, True), ("Git", 1.0, False)],
        "preferred": [("FastAPI", 1.4), ("Django", 1.3), ("Flask", 1.0), ("PostgreSQL", 1.2), ("Docker", 1.1), ("Pytest", 1.1)],
    },
    {
        "role_title": "Full Stack Developer",
        "domain": "Web Development",
        "experience_level": "Mid-Level",
        "description": "Builds end-to-end web applications spanning responsive React frontends, Node.js or Python backend APIs, databases, and cloud deployment.",
        "prerequisites": ["HTML/CSS & JavaScript", "HTTP lifecycle", "Basic SQL/NoSQL"],
        "required": [("JavaScript", 1.9, True), ("React", 1.8, True), ("Node.js", 1.6, True), ("SQL", 1.4, False), ("REST APIs", 1.5, False), ("Git", 1.0, False)],
        "preferred": [("TypeScript", 1.3), ("PostgreSQL", 1.2), ("Docker", 1.1), ("Tailwind CSS", 0.9), ("Next.js", 1.1), ("AWS", 1.0)],
    },
    {
        "role_title": "Frontend Developer",
        "domain": "Web Development",
        "experience_level": "Entry to Mid-Level",
        "description": "Crafts fast, accessible, responsive user interfaces using modern JavaScript, TypeScript, React, and CSS design systems.",
        "prerequisites": ["Semantic HTML/CSS", "DOM manipulation", "Responsive layouts"],
        "required": [("HTML/CSS", 1.8, True), ("JavaScript", 2.0, True), ("React", 1.9, True), ("Git", 1.0, False)],
        "preferred": [("TypeScript", 1.4), ("Tailwind CSS", 1.1), ("Next.js", 1.2), ("REST APIs", 1.1), ("GraphQL", 0.9)],
    },
    {
        "role_title": "Backend Developer",
        "domain": "Software Engineering",
        "experience_level": "Mid-Level",
        "description": "Architects resilient server-side APIs, data models, caching layers, and distributed microservices for high-traffic products.",
        "prerequisites": ["Server-side programming", "Relational databases", "API design"],
        "required": [("REST APIs", 1.9, True), ("SQL", 1.7, True), ("PostgreSQL", 1.5, False), ("Docker", 1.3, False), ("Git", 1.0, False)],
        "preferred": [("Python", 1.3), ("Java", 1.3), ("Node.js", 1.3), ("Redis", 1.1), ("Microservices", 1.4), ("System Design", 1.4), ("Kafka", 1.0)],
    },
    {
        "role_title": "Software Engineer",
        "domain": "Software Engineering",
        "experience_level": "Entry to Senior",
        "description": "Solves complex engineering problems across the software lifecycle with strong foundations in algorithms, system design, testing, and clean code.",
        "prerequisites": ["Programming fundamentals", "Data structures", "Debugging skills"],
        "required": [("Data Structures & Algorithms", 2.0, True), ("Git", 1.2, True), ("SQL", 1.3, False), ("REST APIs", 1.3, False)],
        "preferred": [("Python", 1.3), ("Java", 1.3), ("C++", 1.1), ("System Design", 1.5), ("Docker", 1.0), ("CI/CD", 1.0), ("Cloud Computing", 1.0)],
    },
    {
        "role_title": "Data Analyst",
        "domain": "Data & Analytics",
        "experience_level": "Entry to Mid-Level",
        "description": "Transforms raw organizational datasets into actionable insights through SQL querying, statistical analysis, Python notebooks, and BI dashboards.",
        "prerequisites": ["Spreadsheet modeling", "SQL querying", "Basic statistics"],
        "required": [("SQL", 2.0, True), ("Python", 1.6, True), ("Statistics", 1.6, True), ("Data Visualization", 1.6, False)],
        "preferred": [("Pandas", 1.3), ("Tableau", 1.3), ("Power BI", 1.3), ("PostgreSQL", 1.0), ("ETL Pipelines", 1.0)],
    },
    {
        "role_title": "Data Scientist",
        "domain": "Data & Analytics",
        "experience_level": "Mid-Level",
        "description": "Applies statistical modeling, feature engineering, and machine learning to build predictive models and run rigorous experiments.",
        "prerequisites": ["Linear algebra & probability", "Python programming", "SQL data extraction"],
        "required": [("Python", 2.0, True), ("Statistics", 1.9, True), ("Machine Learning", 2.0, True), ("Pandas", 1.5, False), ("NumPy", 1.4, False), ("scikit-learn", 1.6, False), ("SQL", 1.4, False)],
        "preferred": [("Deep Learning", 1.2), ("TensorFlow", 1.1), ("PyTorch", 1.1), ("Data Visualization", 1.1), ("Natural Language Processing", 1.1)],
    },
    {
        "role_title": "Machine Learning Engineer",
        "domain": "Artificial Intelligence",
        "experience_level": "Mid to Senior",
        "description": "Trains, optimizes, deploys, and monitors production machine learning systems at scale using modern deep learning frameworks and MLOps tooling.",
        "prerequisites": ["Software engineering practices", "ML algorithms", "Containerization"],
        "required": [("Python", 2.0, True), ("Machine Learning", 2.0, True), ("scikit-learn", 1.6, True), ("Docker", 1.4, False), ("MLOps", 1.5, False)],
        "preferred": [("PyTorch", 1.6), ("TensorFlow", 1.4), ("Deep Learning", 1.4), ("Kubernetes", 1.2), ("AWS", 1.2), ("FastAPI", 1.1), ("CI/CD", 1.0)],
    },
    {
        "role_title": "AI Engineer",
        "domain": "Artificial Intelligence",
        "experience_level": "Mid to Senior",
        "description": "Designs intelligent applications powered by deep learning, NLP, semantic search, embeddings, and production LLM orchestration pipelines.",
        "prerequisites": ["Python proficiency", "ML/NLP concepts", "REST API integration"],
        "required": [("Python", 2.0, True), ("Machine Learning", 1.8, True), ("Natural Language Processing", 1.9, True), ("Deep Learning", 1.6, False), ("REST APIs", 1.4, False)],
        "preferred": [("PyTorch", 1.5), ("TensorFlow", 1.2), ("FastAPI", 1.3), ("Docker", 1.2), ("MLOps", 1.3), ("AWS", 1.1)],
    },
    {
        "role_title": "Cloud Engineer",
        "domain": "Cloud & Infrastructure",
        "experience_level": "Mid-Level",
        "description": "Provisions, secures, and optimizes cloud infrastructure using AWS/Azure/GCP, Infrastructure as Code, networking, and container orchestration.",
        "prerequisites": ["Linux administration", "Networking basics", "Scripting"],
        "required": [("Cloud Computing", 2.0, True), ("Linux", 1.7, True), ("Docker", 1.6, True), ("AWS", 1.6, False), ("Terraform", 1.5, False)],
        "preferred": [("Kubernetes", 1.5), ("Azure", 1.2), ("Google Cloud Platform", 1.2), ("CI/CD", 1.3), ("Bash", 1.1), ("Network Security", 1.1)],
    },
    {
        "role_title": "DevOps Engineer",
        "domain": "Cloud & Infrastructure",
        "experience_level": "Mid-Level",
        "description": "Automates build, test, release, and infrastructure workflows while improving reliability, observability, and deployment velocity.",
        "prerequisites": ["Linux & shell scripting", "Git workflows", "Container basics"],
        "required": [("Linux", 1.8, True), ("Docker", 1.9, True), ("CI/CD", 2.0, True), ("Git", 1.4, False), ("Kubernetes", 1.6, False)],
        "preferred": [("Terraform", 1.5), ("AWS", 1.4), ("GitHub Actions", 1.2), ("Jenkins", 1.1), ("Bash", 1.2), ("Monitoring & Observability", 1.4)],
    },
    {
        "role_title": "Cybersecurity Analyst",
        "domain": "Security",
        "experience_level": "Entry to Mid-Level",
        "description": "Monitors enterprise systems for threats, investigates security incidents, hardens network infrastructure, and conducts vulnerability assessments.",
        "prerequisites": ["TCP/IP networking", "Operating system security", "Risk fundamentals"],
        "required": [("Cybersecurity", 2.0, True), ("Network Security", 1.9, True), ("Linux", 1.5, True), ("SIEM", 1.6, False)],
        "preferred": [("Penetration Testing", 1.4), ("Python", 1.2), ("Bash", 1.1), ("Cloud Computing", 1.1), ("AWS", 1.0)],
    },
    {
        "role_title": "Data Engineer",
        "domain": "Data & Analytics",
        "experience_level": "Mid-Level",
        "description": "Builds reliable batch and streaming ETL pipelines, scalable data warehouses, and orchestration workflows supporting analytics and ML teams.",
        "prerequisites": ["Advanced SQL", "Python scripting", "Relational data modeling"],
        "required": [("SQL", 2.0, True), ("Python", 1.9, True), ("ETL Pipelines", 1.9, True), ("Data Warehousing", 1.7, False)],
        "preferred": [("Apache Spark", 1.5), ("Apache Airflow", 1.4), ("PostgreSQL", 1.2), ("Docker", 1.1), ("AWS", 1.2), ("Kafka", 1.2)],
    },
    {
        "role_title": "Database Administrator",
        "domain": "Data & Infrastructure",
        "experience_level": "Mid-Level",
        "description": "Manages database availability, performance tuning, indexing strategies, security, replication, and backup/recovery operations.",
        "prerequisites": ["Relational database theory", "SQL mastery", "Linux basics"],
        "required": [("SQL", 2.0, True), ("PostgreSQL", 1.8, True), ("Database Optimization", 1.9, True), ("Backup & Recovery", 1.6, False)],
        "preferred": [("MySQL", 1.4), ("Linux", 1.3), ("MongoDB", 1.0), ("Redis", 1.0), ("Cloud Computing", 1.1), ("Bash", 1.0)],
    },
]

# Verified official docs & educational learning resources
RESOURCES_SEED = [
    ("Python", "The Official Python Tutorial", "Python Software Foundation", "Documentation", "Beginner", 8.0, "https://docs.python.org/3/tutorial/"),
    ("Java", "Dev.java Official Java Tutorials", "Oracle", "Documentation", "Beginner", 12.0, "https://dev.java/learn/"),
    ("JavaScript", "MDN JavaScript Guide", "Mozilla MDN", "Documentation", "Beginner", 12.0, "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide"),
    ("TypeScript", "TypeScript Handbook", "Microsoft", "Documentation", "Beginner", 8.0, "https://www.typescriptlang.org/docs/handbook/intro.html"),
    ("SQL", "PostgreSQL Tutorial", "PostgreSQL Global Development Group", "Documentation", "Beginner", 8.0, "https://www.postgresql.org/docs/current/tutorial.html"),
    ("C++", "Learn C++ Fundamentals", "learncpp.com", "Tutorial", "Beginner", 16.0, "https://www.learncpp.com/"),
    ("HTML/CSS", "MDN Learn Web Development", "Mozilla MDN", "Documentation", "Beginner", 10.0, "https://developer.mozilla.org/en-US/docs/Learn"),
    ("React", "React Official Quick Start & Learn Guide", "Meta / react.dev", "Documentation", "Beginner", 10.0, "https://react.dev/learn"),
    ("Next.js", "Next.js App Router Learn Course", "Vercel", "Online Course", "Intermediate", 10.0, "https://nextjs.org/learn"),
    ("Node.js", "Node.js Official Learning Guide", "OpenJS Foundation", "Documentation", "Beginner", 8.0, "https://nodejs.org/en/learn/getting-started/introduction-to-nodejs"),
    ("Spring Boot", "Spring Boot Official Guides", "VMware / Spring.io", "Tutorial", "Beginner", 10.0, "https://spring.io/guides"),
    ("Spring Framework", "Spring Framework Reference Documentation", "VMware / Spring.io", "Documentation", "Intermediate", 12.0, "https://docs.spring.io/spring-framework/reference/"),
    ("Django", "Django Official Tutorial", "Django Software Foundation", "Documentation", "Beginner", 10.0, "https://docs.djangoproject.com/en/stable/intro/tutorial01/"),
    ("FastAPI", "FastAPI Official User Guide", "Tiangolo", "Documentation", "Beginner", 6.0, "https://fastapi.tiangolo.com/tutorial/"),
    ("REST APIs", "MDN HTTP & RESTful Web Services Guide", "Mozilla MDN", "Documentation", "Beginner", 5.0, "https://developer.mozilla.org/en-US/docs/Web/HTTP"),
    ("PostgreSQL", "PostgreSQL Administration & Indexing Docs", "PostgreSQL", "Documentation", "Intermediate", 10.0, "https://www.postgresql.org/docs/current/indexes.html"),
    ("Docker", "Docker Official Get Started Guide", "Docker Inc.", "Documentation", "Beginner", 6.0, "https://docs.docker.com/get-started/"),
    ("Kubernetes", "Kubernetes Basics Interactive Tutorial", "CNCF / Kubernetes", "Tutorial", "Intermediate", 10.0, "https://kubernetes.io/docs/tutorials/kubernetes-basics/"),
    ("Git", "Pro Git Book (Official)", "Git SCM", "Technical Book", "Beginner", 8.0, "https://git-scm.com/book/en/v2"),
    ("GitHub Actions", "GitHub Actions Documentation", "GitHub", "Documentation", "Beginner", 4.0, "https://docs.github.com/en/actions"),
    ("Terraform", "HashiCorp Terraform Tutorials", "HashiCorp", "Tutorial", "Intermediate", 8.0, "https://developer.hashicorp.com/terraform/tutorials"),
    ("AWS", "AWS Skill Builder Cloud Essentials", "Amazon Web Services", "Online Course", "Beginner", 12.0, "https://aws.amazon.com/training/digital/"),
    ("Azure", "Microsoft Learn: Azure Fundamentals", "Microsoft", "Online Course", "Beginner", 10.0, "https://learn.microsoft.com/en-us/training/paths/microsoft-azure-fundamentals-describe-cloud-concepts/"),
    ("Google Cloud Platform", "Google Cloud Documentation & Quickstarts", "Google Cloud", "Documentation", "Beginner", 8.0, "https://cloud.google.com/docs"),
    ("Linux", "Linux Journey Fundamentals", "Linux Journey", "Tutorial", "Beginner", 10.0, "https://linuxjourney.com/"),
    ("Pandas", "Pandas 10 Minutes & User Guide", "PyData", "Documentation", "Beginner", 6.0, "https://pandas.pydata.org/docs/user_guide/10min.html"),
    ("NumPy", "NumPy Quickstart Guide", "NumPy", "Documentation", "Beginner", 5.0, "https://numpy.org/doc/stable/user/quickstart.html"),
    ("scikit-learn", "scikit-learn Official User Guide", "scikit-learn", "Documentation", "Intermediate", 12.0, "https://scikit-learn.org/stable/user_guide.html"),
    ("TensorFlow", "TensorFlow Core Tutorials", "Google / TensorFlow", "Tutorial", "Intermediate", 14.0, "https://www.tensorflow.org/tutorials"),
    ("PyTorch", "PyTorch Official Tutorials", "Meta / PyTorch", "Tutorial", "Intermediate", 14.0, "https://pytorch.org/tutorials/"),
    ("Apache Spark", "Apache Spark Quick Start", "Apache Software Foundation", "Documentation", "Intermediate", 10.0, "https://spark.apache.org/docs/latest/quick-start.html"),
    ("Apache Airflow", "Apache Airflow Official Tutorials", "Apache Software Foundation", "Tutorial", "Intermediate", 8.0, "https://airflow.apache.org/docs/apache-airflow/stable/tutorial/index.html"),
    ("Machine Learning", "Google Machine Learning Crash Course", "Google", "Online Course", "Beginner", 15.0, "https://developers.google.com/machine-learning/crash-course"),
    ("Deep Learning", "Deep Learning Specialization Overview", "DeepLearning.AI", "Online Course", "Intermediate", 20.0, "https://www.deeplearning.ai/courses/"),
    ("Natural Language Processing", "Hugging Face NLP Course", "Hugging Face", "Online Course", "Intermediate", 16.0, "https://huggingface.co/learn/nlp-course"),
    ("Data Visualization", "Matplotlib & Data Viz Tutorials", "Matplotlib", "Tutorial", "Beginner", 6.0, "https://matplotlib.org/stable/tutorials/index.html"),
    ("CI/CD", "GitHub Actions CI/CD Guides", "GitHub", "Documentation", "Intermediate", 6.0, "https://docs.github.com/en/actions/use-cases-and-examples"),
    ("Microservices", "Microservices.io Architecture Patterns", "Chris Richardson", "Documentation", "Intermediate", 10.0, "https://microservices.io/patterns/index.html"),
    ("Cybersecurity", "OWASP Top Ten Web Security Guide", "OWASP Foundation", "Documentation", "Beginner", 6.0, "https://owasp.org/www-project-top-ten/"),
    ("Network Security", "NIST Cybersecurity Framework", "NIST", "Documentation", "Intermediate", 8.0, "https://www.nist.gov/cyberframework"),
    ("Penetration Testing", "OWASP Web Security Testing Guide", "OWASP Foundation", "Technical Book", "Intermediate", 14.0, "https://owasp.org/www-project-web-security-testing-guide/"),
    ("System Design", "AWS Well-Architected Framework", "Amazon Web Services", "Documentation", "Intermediate", 10.0, "https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html"),
    ("Statistics", "Khan Academy Statistics & Probability", "Khan Academy", "Online Course", "Beginner", 14.0, "https://www.khanacademy.org/math/statistics-probability"),
    ("MLOps", "MLOps Principles & Architecture", "ml-ops.org", "Documentation", "Intermediate", 8.0, "https://ml-ops.org/"),
    ("Data Structures & Algorithms", "Visualgo Algorithm Visualizations", "NUS Visualgo", "Practical Exercise", "Beginner", 12.0, "https://visualgo.net/en"),
    ("Database Optimization", "Use The Index, Luke (SQL Tuning Guide)", "Markus Winand", "Technical Book", "Intermediate", 8.0, "https://use-the-index-luke.com/"),
    ("Cloud Computing", "Cloud Native Computing Foundation Trail Map", "CNCF", "Documentation", "Beginner", 6.0, "https://landscape.cncf.io/"),
    ("ETL Pipelines", "Airflow & ETL Concepts Guide", "Apache Software Foundation", "Documentation", "Intermediate", 8.0, "https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/index.html"),
    ("Data Warehousing", "PostgreSQL Partitioning & Analytics", "PostgreSQL", "Documentation", "Intermediate", 8.0, "https://www.postgresql.org/docs/current/ddl-partitioning.html"),
    ("Backup & Recovery", "PostgreSQL Backup & Restore Docs", "PostgreSQL", "Documentation", "Intermediate", 6.0, "https://www.postgresql.org/docs/current/backup.html"),
    ("Monitoring & Observability", "Prometheus Getting Started", "Prometheus / CNCF", "Documentation", "Intermediate", 6.0, "https://prometheus.io/docs/prometheus/latest/getting_started/"),
    ("SIEM", "Splunk Security Documentation", "Splunk", "Documentation", "Intermediate", 8.0, "https://docs.splunk.com/Documentation/Splunk"),
    ("Redis", "Redis Official Get Started Guide", "Redis", "Documentation", "Beginner", 4.0, "https://redis.io/docs/latest/develop/get-started/"),
    ("Pytest", "Pytest Official Getting Started", "pytest", "Documentation", "Beginner", 4.0, "https://docs.pytest.org/en/stable/getting-started.html"),
    ("JUnit", "JUnit 5 User Guide", "JUnit Team", "Documentation", "Beginner", 4.0, "https://junit.org/junit5/docs/current/user-guide/"),
    ("Tableau", "Tableau Free Training Videos", "Salesforce / Tableau", "Online Course", "Beginner", 6.0, "https://www.tableau.com/learn/training"),
    ("Power BI", "Microsoft Learn: Power BI Path", "Microsoft", "Online Course", "Beginner", 8.0, "https://learn.microsoft.com/en-us/training/powerplatform/power-bi"),
]


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # 1. Default admin user
        admin = db.query(User).filter(User.email == settings.ADMIN_EMAIL.lower()).first()
        if not admin:
            admin = User(
                full_name="Platform Administrator",
                email=settings.ADMIN_EMAIL.lower(),
                password_hash=hash_password(settings.ADMIN_PASSWORD),
                role="admin",
                headline="CareerPath AI System Administrator",
            )
            db.add(admin)
            db.commit()
            print(f"[+] Created admin user: {admin.email}")

        # 2. Skills taxonomy
        skill_map: dict[str, Skill] = {s.skill_name: s for s in db.query(Skill).all()}
        created_skills = 0
        for name, cat, aliases in SKILLS_SEED:
            if name not in skill_map:
                sk = Skill(skill_name=name, category=cat, normalized_alias=aliases)
                db.add(sk)
                db.flush()
                skill_map[name] = sk
                created_skills += 1
        db.commit()
        print(f"[+] Skills taxonomy ready ({len(skill_map)} total, {created_skills} added)")

        # 3. Job roles & role_skills
        existing_roles = {r.role_title: r for r in db.query(JobRole).all()}
        created_roles = 0
        for rd in ROLES_SEED:
            if rd["role_title"] in existing_roles:
                continue
            role = JobRole(
                role_title=rd["role_title"],
                domain=rd["domain"],
                experience_level=rd["experience_level"],
                description=rd["description"],
                prerequisites=rd["prerequisites"],
            )
            db.add(role)
            db.flush()
            role.faiss_vector_id = role.role_id
            for sk_name, weight, is_found in rd["required"]:
                if sk_name in skill_map:
                    db.add(
                        RoleSkill(
                            role_id=role.role_id,
                            skill_id=skill_map[sk_name].skill_id,
                            req_type="REQUIRED",
                            priority_weight=weight,
                            is_foundational=is_found,
                        )
                    )
            for sk_name, weight in rd["preferred"]:
                if sk_name in skill_map:
                    db.add(
                        RoleSkill(
                            role_id=role.role_id,
                            skill_id=skill_map[sk_name].skill_id,
                            req_type="PREFERRED",
                            priority_weight=weight,
                            is_foundational=False,
                        )
                    )
            created_roles += 1
        db.commit()
        total_roles = db.query(JobRole).count()
        print(f"[+] Job roles ready ({total_roles} total, {created_roles} added)")

        # 4. Learning resources
        existing_urls = {r.resource_url for r in db.query(LearningResource).all()}
        created_res = 0
        for sk_name, title, provider, rtype, level, hours, url in RESOURCES_SEED:
            if sk_name not in skill_map or url in existing_urls:
                continue
            db.add(
                LearningResource(
                    skill_id=skill_map[sk_name].skill_id,
                    title=title,
                    provider=provider,
                    resource_type=rtype,
                    difficulty_level=level,
                    estimated_hours=hours,
                    resource_url=url,
                )
            )
            existing_urls.add(url)
            created_res += 1
        db.commit()
        print(f"[+] Learning resources ready ({db.query(LearningResource).count()} total, {created_res} added)")

        # 5. Build vector index
        roles_full = (
            db.query(JobRole)
            .options(joinedload(JobRole.role_skills).joinedload(RoleSkill.skill))
            .order_by(JobRole.role_id)
            .all()
        )
        meta = role_vector_index.rebuild(roles_full)
        print(f"[+] Vector index built: {meta}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
