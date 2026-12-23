"""Synthetic test data for the Milestone 2 evaluation: 16 resumes (strong, mid, weak; varied layouts; two scanned-style
PDFs) and 3 job descriptions. Every name, email and phone number is made up (example.com, 555 numbers).

    python -m eval.synthetic OUT_DIR
"""
import os
import random
import sys

import docx
import fitz
import numpy as np
from PIL import Image, ImageDraw, ImageFont

JDS = {
"jd1_sql_developer.txt": """SQL Developer

About us
We are a mid-size analytics company building reporting products for retailers.

Responsibilities
- Design and maintain database objects for our reporting platform
- Work with analysts to turn business questions into queries

Requirements
- 3 to 5 years of SQL development experience
- Strong SQL skills including joins, subqueries, CTEs and window functions
- Experience writing stored procedures, functions, views, and triggers
- Query optimization and indexing experience
- SQL Server, Oracle or MySQL
- Bachelor's degree in Computer Science or a related field
- Strong debugging skills
- Communication and teamwork

Nice to have
- Experience with SSIS or other ETL tools
- Python scripting
- Power BI or Tableau

Benefits
- Health insurance and flexible hours
""",
"jd2_data_analyst.txt": """Data Analyst

Requirements
- 2+ years of experience in data analysis
- Strong SQL and Excel skills
- Experience with Tableau or Power BI
- Knowledge of statistics
- Bachelor's degree in a quantitative field
- Excellent communication skills

Nice to have
- Python or R
- A/B testing experience
""",
"jd3_backend_python.txt": """Backend Python Engineer

Responsibilities
- Build and operate REST services
- Collaborate with product managers

Requirements
- 3+ years of backend development in Python
- Experience with FastAPI, Flask or Django
- PostgreSQL and Redis
- Docker and CI/CD pipelines
- Experience with Kafka or RabbitMQ
- Bachelor's degree in Computer Science

Nice to have
- Kubernetes
- AWS
""",
}

# (file, layout, text). The text carries the layout quirks: bullet glyphs, inline headings, wrapped lines.
R = {}
R["strong_01_priya_nair.pdf"] = ("single", """Priya Nair
priya.nair@example.com | +91 555 010 1001 | Pune

SUMMARY
SQL developer with five years of experience building reporting databases for retail clients.

EXPERIENCE
Senior SQL Developer, Northwind Retail Ltd   Mar 2020 - Present
- Wrote stored procedures, functions, views and triggers for the order and inventory
  databases on SQL Server.
- Tuned slow queries using execution plans and indexing, cutting nightly report time from 90 to 25 minutes.
- Built SSIS packages that load daily sales data into the warehouse.
SQL Developer, Contoso Analytics   Jun 2018 - Feb 2020
- Wrote complex joins, subqueries, CTEs and window functions for dashboards.
- Debugged production data issues with the support team and documented fixes.

EDUCATION
B.Tech in Computer Science, Example Institute of Technology, 2018

SKILLS
SQL Server, Oracle, T-SQL, SSIS, Power BI, Python
""")
R["strong_02_rahul_deshmukh.pdf"] = ("two_column", """Rahul Deshmukh
rahul.d@example.com | +91 555 010 1002

PROFESSIONAL PROFILE
Database developer, six years, focused on Oracle and performance work.

CAREER DETAILS
Database Developer, Globex Systems   Jan 2019 - Present
- Developed PL/SQL stored procedures, functions, packages and triggers for a billing system.
- Created views and materialized views for reporting.
- Optimised queries and indexes on Oracle 19c.
Junior Developer, Initech   Jul 2016 - Dec 2018
- Wrote SQL for monthly reports; used window functions and CTEs.

Education: B.E. in Information Technology, Sample College of Engineering, 2016
Technical Proficiency: Oracle, PL/SQL, MySQL, Python, Tableau
""")
R["strong_03_meera_krishnan.docx"] = ("docx", """Meera Krishnan
meera.k@example.com | +91 555 010 1003

SUMMARY
Backend and SQL developer with four years of experience in finance systems.

EXPERIENCE
SQL Developer, Fabrikam Finance   Feb 2021 - Present
• Designed tables, views and triggers in MySQL and SQL Server.
• Wrote stored procedures and functions to compute month-end balances.
• Indexing and query optimization on tables with 200M rows.
• Troubleshot data issues and wrote Python scripts to automate checks.

EDUCATION
Bachelor of Technology in Computer Science, 2020

SKILLS
SQL Server, MySQL, Python, Power BI
""")
R["strong_04_arjun_bhatt.pdf"] = ("single", """Arjun Bhatt
arjun.bhatt@example.com +91 555 010 1004

Experience
Lead SQL Developer, Adventure Works   Aug 2017 - Present
 ▪ Lead a team of four; wrote stored procedures, views, functions and triggers on SQL Server.
 ▪ Performance tuning with execution plans and indexes; improved key reports by 70 percent.
 ▪ Built ETL with SSIS and SQL Agent jobs.
Education
BCA and MCA, Example University, 2017
Skills: SQL Server, T-SQL, SSIS, SSRS, Oracle, Python
""")
R["strong_05_sana_qureshi.pdf"] = ("single", """Sana Qureshi
sana.q@example.com | +91 555 010 1005

WORK EXPERIENCE
Data Engineer, Wingtip Toys   Apr 2019 - Present
- Maintained a PostgreSQL and MySQL warehouse; wrote functions, views and triggers to
  keep derived tables in sync, and stored procedures for the nightly load.
- Reviewed query plans and added indexes to remove table scans in the reporting layer.
- Wrote joins, CTEs and window functions for analysts and built Tableau dashboards.
SQL Analyst, Tailspin Co   Jun 2017 - Mar 2019
- Daily reporting in SQL Server.

ACADEMIC BACKGROUND
B.Sc in Computer Science, 2017

TECHNOLOGIES
PostgreSQL, MySQL, SQL Server, Python, Tableau
""")
R["mid_06_vikram_singh.pdf"] = ("single", """Vikram Singh
vikram.s@example.com | +91 555 010 1006

EXPERIENCE
Junior SQL Developer, Litware Inc   Jan 2023 - Present
- Wrote SQL queries and views for weekly reports in MySQL.
- Created a few stored procedures under guidance.
- Fixed bugs in existing queries.

EDUCATION
B.Sc in Computer Science, 2022

SKILLS
MySQL, SQL, Excel, Power BI
""")
R["mid_07_neha_joshi.pdf"] = ("single", """Neha Joshi
neha.j@example.com | +91 555 010 1007

SUMMARY
Analyst moving into database development.

EXPERIENCE
Business Analyst, Proseware   Jul 2022 - Present
- Wrote SQL joins and subqueries in SQL Server to prepare reports.
- Built Power BI dashboards.
- Worked with developers on requirements.

EDUCATION
B.Com, 2022

SKILLS
SQL Server, Excel, Power BI
""")
R["mid_08_karan_malhotra.docx"] = ("docx", """Karan Malhotra
karan.m@example.com

EXPERIENCE
Software Engineer, Coho Vineyard   Mar 2021 - Present
• Backend work in Java with an Oracle database; wrote simple SQL and a few triggers.
• Fixed production defects.

EDUCATION
B.Tech in Mechanical Engineering, 2020

SKILLS
Java, Oracle, SQL, Git
""")
R["mid_09_isha_verma.pdf"] = ("single", """Isha Verma
isha.v@example.com | +91 555 010 1009

EXPERIENCE
Data Analyst, Alpine Ski House   Jan 2022 - Present
- Wrote SQL with CTEs and window functions in PostgreSQL for product analytics.
- Automated reports with Python.
- Presented findings to stakeholders.

EDUCATION
B.Sc in Statistics, 2021

SKILLS
SQL, PostgreSQL, Python, Tableau
""")
R["mid_10_dev_patel.pdf"] = ("single", """Dev Patel
dev.p@example.com | +91 555 010 1010

EXPERIENCE
Trainee Developer, Margie's Travel   Jun 2023 - Present
- Wrote SQL queries and one stored procedure for the booking database in MySQL.
- Learnt indexing basics while tuning two slow reports.

EDUCATION
B.Tech in Computer Science, 2023

SKILLS
MySQL, SQL, Java
""")
R["weak_11_ananya_rao.pdf"] = ("single", """Ananya Rao
ananya.r@example.com | +91 555 010 1011

EDUCATION
BA in English, 2024

SKILLS
HTML, CSS, Excel

PROJECTS
- Built a personal blog with HTML and CSS.
""")
R["weak_12_rohit_gupta.pdf"] = ("single", """Rohit Gupta
rohit.g@example.com

SUMMARY
Fresher interested in databases.

SKILLS
SQL, MySQL, Python

EDUCATION
B.Tech in Electronics, 2024
""")
R["weak_13_tara_menon.pdf"] = ("single", """Tara Menon
tara.m@example.com | +91 555 010 1013

EXPERIENCE
Sales Associate, Woodgrove Store   Jan 2022 - Present
- Customer service and inventory counts.
- Used Excel for stock sheets.

EDUCATION
B.Com, 2021
""")
R["weak_14_sameer_khan.docx"] = ("docx", """Sameer Khan
sameer.k@example.com

SUMMARY
Front-end developer.

EXPERIENCE
Web Developer, Lucerne Publishing   Feb 2022 - Present
• Built landing pages with JavaScript, React and CSS.
• Fixed browser bugs.

EDUCATION
B.Sc in Computer Applications, 2021

SKILLS
JavaScript, React, CSS, HTML
""")
SCANNED = {
"scan_15_leela_pillai.pdf": """Leela Pillai
leela.p@example.com | +91 555 010 1015

EXPERIENCE
SQL Developer, Blue Yonder Foods   Sep 2018 - Present
- Wrote stored procedures, functions, views and triggers on SQL Server.
- Query optimization and indexing for the sales warehouse.
- Built SSIS packages for daily loads.

EDUCATION
B.Tech in Computer Science, 2018

SKILLS
SQL Server, T-SQL, SSIS, Power BI
""",
"scan_16_omar_sheikh.pdf": """Omar Sheikh
omar.s@example.com | +91 555 010 1016

EXPERIENCE
Junior Database Analyst, Humongous Insurance   Jan 2023 - Present
- Wrote SQL queries and views in MySQL for claims reports.
- Basic stored procedures.

EDUCATION
B.Sc in Information Technology, 2022

SKILLS
MySQL, SQL, Excel
""",
}


def _pdf_single(path, text, size=10, left=50):
    doc = fitz.open()
    page = doc.new_page()
    page.insert_textbox(fitz.Rect(left, 50, 560, 800), text, fontsize=size, fontname="helv")
    doc.save(path)
    doc.close()


def _pdf_two_column(path, text):
    """Header across the top, the body in two columns (left column first)."""
    head, _, body = text.partition("\n\n")
    lines = body.split("\n")
    mid = len(lines) // 2
    doc = fitz.open()
    page = doc.new_page()
    page.insert_textbox(fitz.Rect(40, 40, 560, 100), head, fontsize=12, fontname="hebo")
    page.insert_textbox(fitz.Rect(40, 110, 290, 800), "\n".join(lines[:mid]), fontsize=9.5)
    page.insert_textbox(fitz.Rect(310, 110, 560, 800), "\n".join(lines[mid:]), fontsize=9.5)
    doc.save(path)
    doc.close()


def _docx(path, text):
    d = docx.Document()
    for line in text.split("\n"):
        d.add_paragraph(line)
    d.save(path)


def _scanned(path, text, seed):
    """An image-only PDF: the text is drawn on a bitmap, rotated slightly, with noise, then embedded as a picture."""
    rng = np.random.default_rng(seed)
    img = Image.new("L", (1240, 1754), 255)
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 26)
    except OSError:
        font = ImageFont.load_default()
    y = 90
    for line in text.split("\n"):
        d.text((90, y), line, fill=20, font=font)
        y += 38
    img = img.rotate(float(rng.uniform(-1.2, 1.2)), fillcolor=255, resample=Image.BICUBIC)
    arr = np.asarray(img, dtype=float) + rng.normal(0, 9, (1754, 1240))
    img = Image.fromarray(np.clip(arr, 0, 255).astype("uint8"))
    png = path + ".png"
    img.save(png)
    doc = fitz.open()
    page = doc.new_page()
    page.insert_image(page.rect, filename=png)
    doc.save(path)
    doc.close()
    os.remove(png)


def build(out: str) -> dict:
    os.makedirs(out, exist_ok=True)
    made = {"resumes": [], "jds": []}
    for name, (layout, text) in R.items():
        p = os.path.join(out, name)
        {"single": _pdf_single, "two_column": _pdf_two_column, "docx": _docx}[layout](p, text) if layout != "single" else _pdf_single(p, text)
        made["resumes"].append(name)
    for i, (name, text) in enumerate(SCANNED.items()):
        _scanned(os.path.join(out, name), text, seed=i)
        made["resumes"].append(name)
    for name, text in JDS.items():
        with open(os.path.join(out, name), "w") as fh:
            fh.write(text)
        made["jds"].append(name)
    return made


if __name__ == "__main__":
    print(build(sys.argv[1] if len(sys.argv) > 1 else "eval/synthetic_data"))
