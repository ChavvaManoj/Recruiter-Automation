import os
import time
import random
import smtplib
import pandas as pd

from email.message import EmailMessage
from dotenv import load_dotenv

# ==========================
# CONFIGURATION
# ==========================

EXCEL_FILE = "recruiters_deduplicated.xlsx"
RESUME_FILE = "resume.pdf"

MIN_DELAY = 45
MAX_DELAY = 90
MAX_EMAILS_PER_RUN = 300

emails_sent = 0

# ==========================
# LOAD ENVIRONMENT VARIABLES
# ==========================

load_dotenv()

EMAIL = os.getenv("EMAIL")
APP_PASSWORD = os.getenv("APP_PASSWORD")

if not EMAIL or not APP_PASSWORD:
    raise Exception("EMAIL or APP_PASSWORD missing in .env")

# ==========================
# READ EXCEL
# ==========================

# ==========================
# READ EXCEL
# ==========================

df = pd.read_excel(EXCEL_FILE)

print("Columns found:")
print(df.columns.tolist())

# Create Status column if missing
if "Status" not in df.columns:
    df["Status"] = ""

# Ensure required columns exist
required_columns = ["Name", "Email", "Company"]

for col in required_columns:
    if col not in df.columns:
        raise Exception(f"Missing required column: {col}")


# ==========================
# SEND EMAILS
# ==========================

for index, row in df.iterrows():

    try:
        name = str(row["Name"]).strip()
        first_name = name.split()[0]

        recruiter_email = str(row["Email"]).strip()
        company = str(row["Company"]).strip()

        status = str(row["Status"]).strip().upper()

        if status in ["SENT", "BOUNCED"]:
            print(f"Skipping {recruiter_email} (already sent)")
            continue

        subject = f"Java Full Stack Developer | Exploring Opportunities at {company}"

        body = f"""
Hi {first_name},

I came across opportunities at {company} and would love to be considered for any Java Full Stack or Backend Developer openings.

Quick snapshot:

• 2+ years of experience building enterprise applications using Spring Boot, React, PostgreSQL, and REST APIs
• Experience working on large-scale enterprise and government systems with a focus on reliability and performance
• Strong foundation in backend development, database design, and full-stack application development

Portfolio:
https://manoj-chavva-resume.vercel.app

I've attached my resume for your review and would appreciate the opportunity to discuss any suitable openings.

Thank you for your time and consideration.

Best Regards,
Manoj Chavva

LinkedIn:
https://www.linkedin.com/in/manoj-chavva-b26548217/
"""

        msg = EmailMessage()
        msg["From"] = EMAIL
        msg["To"] = recruiter_email
        msg["Subject"] = subject

        msg.set_content(body)

        # Attach Resume
        with open(RESUME_FILE, "rb") as f:
            file_data = f.read()

        msg.add_attachment(
            file_data,
            maintype="application",
            subtype="pdf",
            filename="Manoj_Chavva_Resume.pdf"
        )

        # Send Email
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(EMAIL, APP_PASSWORD)
            smtp.send_message(msg)

        print(f"✓ Sent to {name} ({recruiter_email})")

        df.at[index, "Status"] = "SENT"

        emails_sent += 1

        if emails_sent >= MAX_EMAILS_PER_RUN:
            df.to_excel(EXCEL_FILE, index=False)

            print(f"\nReached limit of {MAX_EMAILS_PER_RUN} successful emails.")
            break


        # Save progress
        df.to_excel(EXCEL_FILE, index=False)

        delay = random.randint(MIN_DELAY, MAX_DELAY)

        print(f"Waiting {delay} seconds...\n")

        time.sleep(delay)
    
    

    except Exception as e:
        print(f"✗ Failed: {recruiter_email}")
        print(e)

        df.at[index, "Status"] = "FAILED"
        df.to_excel(EXCEL_FILE, index=False)

print("\nCompleted.")