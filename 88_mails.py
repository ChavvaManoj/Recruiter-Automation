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

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

EXCEL_FILE = os.path.join(
    SCRIPT_DIR,
    "88_mails.xlsx"
)

RESUME_FILE = os.path.join(
    SCRIPT_DIR,
    "resume.pdf"
)

MIN_DELAY = 15
MAX_DELAY = 30

MAX_EMAILS_PER_RUN = 100

SAVE_EVERY_N = 1

emails_sent = 0
unsaved_changes = False

# ==========================
# LOAD ENVIRONMENT VARIABLES
# ==========================

load_dotenv()

EMAIL = os.getenv("EMAIL")
APP_PASSWORD = os.getenv("APP_PASSWORD")

if not EMAIL or not APP_PASSWORD:
    raise Exception(
        "EMAIL or APP_PASSWORD missing in .env"
    )

# ==========================
# VALIDATE FILES
# ==========================

if not os.path.exists(EXCEL_FILE):
    raise FileNotFoundError(
        f"Excel file not found: {EXCEL_FILE}"
    )

if not os.path.exists(RESUME_FILE):
    raise FileNotFoundError(
        f"Resume not found: {RESUME_FILE}"
    )

# ==========================
# LOAD RESUME ONCE
# ==========================

with open(RESUME_FILE, "rb") as f:
    RESUME_DATA = f.read()

# ==========================
# READ EXCEL
# ==========================

df = pd.read_excel(EXCEL_FILE)

print("\nColumns found:")
print(df.columns.tolist())

print(f"\nTotal rows: {len(df)}\n")

if "Status" not in df.columns:
    df["Status"] = ""

required_columns = [
    "Company",
    "HR EMAIL ID",
    "CompanySpecific"
]

for col in required_columns:

    if col not in df.columns:
        raise Exception(
            f"Missing required column: {col}"
        )

# ==========================
# HELPERS
# ==========================

def is_valid_email(email):

    return (
        isinstance(email, str)
        and "@"
        in email
        and "."
        in email.split("@")[-1]
    )


def safe_save(df, file_path, label=""):

    try:

        df.to_excel(
            file_path,
            index=False
        )

        suffix = (
            f" ({label})"
            if label
            else ""
        )

        print(
            f"💾 Saved{suffix}"
        )

        return True

    except Exception as e:

        print(
            f"Save failed: {e}"
        )

        return False


def build_message(
    sender,
    recipient,
    company,
    company_specific
):

    subject = (
        f"JJava Full Stack Developer (2 YOE) | Open to Roles at {company}"
    )

    body = f"""
Hello,

{company_specific}

I'm a Java Full Stack Developer with 2+ years building enterprise and government-grade systems — Spring Boot, React, PostgreSQL, and REST APIs end to end.

A few highlights:
- Built and deployed production systems for government clients handling real user load
- Worked across the full stack — Spring Boot APIs, React UI, PostgreSQL schema design, and third-party integrations  
- Comfortable owning features end to end: from requirement to deployment

I've attached my resume. Happy to share more or jump on a quick call if there's a fit.

Best,
Manoj Chavva
📞 +91 9391344958 (WhatsApp available)
LinkedIn: https://www.linkedin.com/in/manoj-chavva-b26548217/
Projects: https://manoj-chavva-resume.vercel.app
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
        filename="Manoj_Chavva_Resume.pdf"
    )

    return msg


# ==========================
# SEND EMAILS
# ==========================

for index, row in df.iterrows():

    recruiter_email = ""

    try:

        recruiter_email = str(
            row["HR EMAIL ID"]
        ).strip()

        company = str(
            row["Company"]
        ).strip()

        company_specific = str(
            row["CompanySpecific"]
        ).strip()

        status = str(
            row["Status"]
        ).strip().upper()

        if status in [
            "SENT",
            "BOUNCED"
        ]:

            print(
                f"Skipping {recruiter_email} ({status})"
            )

            continue

        if (
            not company
            or not recruiter_email
            or not is_valid_email(
                recruiter_email
            )
        ):

            print(
                f"Skipping row {index}"
            )

            df.at[
                index,
                "Status"
            ] = "SKIPPED"

            unsaved_changes = True

            continue

        msg = build_message(
            EMAIL,
            recruiter_email,
            company,
            company_specific
        )

        with smtplib.SMTP_SSL(
            "smtp.gmail.com",
            465
        ) as smtp:

            smtp.login(
                EMAIL,
                APP_PASSWORD
            )

            smtp.send_message(msg)

        print(
            f"✓ Sent to {company} "
            f"({recruiter_email})"
        )

        df.at[
            index,
            "Status"
        ] = "SENT"

        emails_sent += 1

        unsaved_changes = True

        if (
            emails_sent
            % SAVE_EVERY_N
            == 0
        ):

            if safe_save(
                df,
                EXCEL_FILE,
                f"{emails_sent} sent"
            ):

                unsaved_changes = False

        if (
            emails_sent
            >= MAX_EMAILS_PER_RUN
        ):

            print(
                f"\nReached limit of "
                f"{MAX_EMAILS_PER_RUN}"
            )

            break

        delay = random.randint(
            MIN_DELAY,
            MAX_DELAY
        )

        print(
            f"Waiting {delay}s...\n"
        )

        time.sleep(delay)

    except smtplib.SMTPRecipientsRefused:

        print(
            f"✗ Bounced: "
            f"{recruiter_email}"
        )

        df.at[
            index,
            "Status"
        ] = "BOUNCED"

        unsaved_changes = True

    except smtplib.SMTPAuthenticationError:

        print(
            "\n✗ Authentication failed."
        )

        break

    except Exception as e:

        print(
            f"✗ Failed: "
            f"{recruiter_email}"
        )

        print(e)

        df.at[
            index,
            "Status"
        ] = "FAILED"

        unsaved_changes = True

# ==========================
# FINAL SAVE
# ==========================

if unsaved_changes:

    safe_save(
        df,
        EXCEL_FILE,
        "final"
    )

print(
    f"\nDone."
)

print(
    f"Emails sent this run: "
    f"{emails_sent}"
)