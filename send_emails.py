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

# Use absolute paths so the script works regardless of working directory
SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
EXCEL_FILE  = os.path.join(SCRIPT_DIR, "recruiters_deduplicated.xlsx")
RESUME_FILE = os.path.join(SCRIPT_DIR, "resume.pdf")

MIN_DELAY = 45
MAX_DELAY = 90
MAX_EMAILS_PER_RUN = 300
SAVE_EVERY_N = 1           # save after every send — no progress lost if interrupted

emails_sent = 0
unsaved_changes = False

# ==========================
# LOAD ENVIRONMENT VARIABLES
# ==========================

load_dotenv()

EMAIL = os.getenv("EMAIL")
APP_PASSWORD = os.getenv("APP_PASSWORD")

if not EMAIL or not APP_PASSWORD:
    raise Exception("EMAIL or APP_PASSWORD missing in .env")

# ==========================
# VALIDATE FILES EXIST
# ==========================

if not os.path.exists(EXCEL_FILE):
    raise FileNotFoundError(f"Excel file not found: {EXCEL_FILE}")

if not os.path.exists(RESUME_FILE):
    raise FileNotFoundError(f"Resume not found: {RESUME_FILE}")

# Load resume once — avoid re-reading on every iteration
with open(RESUME_FILE, "rb") as f:
    RESUME_DATA = f.read()

# ==========================
# READ EXCEL
# ==========================

df = pd.read_excel(EXCEL_FILE)

print("Columns found:", df.columns.tolist())
print(f"Total rows: {len(df)}\n")

if "Status" not in df.columns:
    df["Status"] = ""

for col in ["Name", "Email", "Company"]:
    if col not in df.columns:
        raise Exception(f"Missing required column: {col}")

# ==========================
# HELPERS
# ==========================

def is_valid_email(email: str) -> bool:
    return isinstance(email, str) and "@" in email and "." in email.split("@")[-1]


def safe_save(dataframe, filepath, label=""):
    """Save the dataframe and print the full path, or surface the real error."""
    try:
        dataframe.to_excel(filepath, index=False)
        tag = f" ({label})" if label else ""
        print(f"  💾 Saved{tag} → {filepath}")
        return True
    except PermissionError:
        print(f"  ⚠️  Save FAILED — close the file in Excel/Numbers first:\n     {filepath}")
    except Exception as e:
        print(f"  ⚠️  Save FAILED — {e}")
    return False


def build_message(sender: str, recipient: str, first_name: str, company: str) -> EmailMessage:

    subject = f"Spring Boot + React Developer — 2 YOE | Open to roles at {company}"

    body = f"""\
Hi {first_name},

I'm a Java Full Stack Developer with 2+ years building enterprise and government-grade systems — and I'd love to explore Backend or Full Stack openings at {company}.

What I bring:

• Spring Boot, React, PostgreSQL, REST APIs — production-grade, not just coursework
• Experience on high-reliability enterprise systems handling real user load
• Clean code practices, API design, and end-to-end ownership of features

My work: https://manoj-chavva-resume.vercel.app
Resume attached.

Happy to jump on a quick call if anything looks like a fit.

Best,
Manoj Chavva
LinkedIn: https://www.linkedin.com/in/manoj-chavva-b26548217/
"""

    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.set_content(body)
    msg.add_attachment(
        RESUME_DATA,
        maintype="application",
        subtype="pdf",
        filename="Manoj_Chavva_Resume.pdf",
    )
    return msg


# ==========================
# SEND EMAILS
# ==========================

for index, row in df.iterrows():
    recruiter_email = ""  # set early so except block can always reference it

    try:
        name             = str(row["Name"]).strip()
        recruiter_email  = str(row["Email"]).strip()
        company          = str(row["Company"]).strip()
        status           = str(row["Status"]).strip().upper()

        # Skip already-processed rows
        # Add "FAILED" here too if you don't want to retry failures
        if status in ["SENT", "BOUNCED"]:
            print(f"  Skipping {recruiter_email} ({status})")
            continue

        # Skip rows with missing or invalid data
        if not name or not company or not is_valid_email(recruiter_email):
            print(f"  Skipping row {index} — missing or invalid data")
            df.at[index, "Status"] = "SKIPPED"
            unsaved_changes = True
            continue

        first_name = name.split()[0]

        msg = build_message(EMAIL, recruiter_email, first_name, company)

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(EMAIL, APP_PASSWORD)
            smtp.send_message(msg)

        print(f"  ✓  {name} <{recruiter_email}>")

        df.at[index, "Status"] = "SENT"
        emails_sent += 1
        unsaved_changes = True

        # Save every N successes to reduce I/O without risking big loss on crash
        if emails_sent % SAVE_EVERY_N == 0:
            if safe_save(df, EXCEL_FILE, label=f"{emails_sent} sent so far"):
                unsaved_changes = False

        if emails_sent >= MAX_EMAILS_PER_RUN:
            print(f"\n  Reached limit of {MAX_EMAILS_PER_RUN} emails. Stopping.")
            break

        delay = random.randint(MIN_DELAY, MAX_DELAY)
        print(f"  ⏳ Waiting {delay}s...\n")
        time.sleep(delay)

    except smtplib.SMTPRecipientsRefused:
        print(f"  ✗  Bounced: {recruiter_email}")
        df.at[index, "Status"] = "BOUNCED"
        unsaved_changes = True

    except smtplib.SMTPAuthenticationError:
        # Auth failure affects all sends — abort immediately
        print("\n  ✗  Authentication failed. Check EMAIL / APP_PASSWORD in .env")
        break

    except Exception as e:
        print(f"  ✗  Failed: {recruiter_email} — {e}")
        df.at[index, "Status"] = "FAILED"
        unsaved_changes = True

# ==========================
# FINAL SAVE
# ==========================

if unsaved_changes:
    safe_save(df, EXCEL_FILE, label="final")

print(f"\nDone. Emails sent this run: {emails_sent}")