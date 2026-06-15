import imaplib
import email
import re
import os
import pandas as pd

from datetime import datetime, timedelta
from dotenv import load_dotenv

# ====================================
# LOAD ENVIRONMENT VARIABLES
# ====================================

load_dotenv()

EMAIL = os.getenv("EMAIL")
APP_PASSWORD = os.getenv("APP_PASSWORD")

if not EMAIL or not APP_PASSWORD:
    raise Exception("EMAIL or APP_PASSWORD missing in .env")

print("====================================")
print(" Gmail Bounce Detector")
print("====================================")

print(f"Connecting to Gmail: {EMAIL}")

# ====================================
# CONNECT TO GMAIL
# ====================================

mail = imaplib.IMAP4_SSL("imap.gmail.com")

print("Logging in...")
mail.login(EMAIL, APP_PASSWORD)

print("Selecting inbox...")
mail.select("inbox")

since_date = (
    datetime.now() - timedelta(days=6)
).strftime("%d-%b-%Y")

print(f"Searching emails since {since_date}")

status, messages = mail.search(
    None,
    f'SINCE "{since_date}"'
)

if status != "OK":
    raise Exception("Failed to search mailbox")

email_ids = messages[0].split()

print(f"Found {len(email_ids)} emails to scan")

# ====================================
# FIND BOUNCE EMAILS
# ====================================

bounce_addresses = []

bounce_keywords = [
    "Delivery Status Notification",
    "Undelivered",
    "Address not found",
    "Mail Delivery Subsystem",
    "failure"
]

for i, eid in enumerate(email_ids, start=1):

    if i % 50 == 0:
        print(f"Processed {i}/{len(email_ids)} emails")

    try:

        _, msg_data = mail.fetch(eid, "(RFC822)")

        for response_part in msg_data:

            if not isinstance(response_part, tuple):
                continue

            msg = email.message_from_bytes(response_part[1])

            subject = msg.get("Subject", "")

            if any(
                keyword.lower() in subject.lower()
                for keyword in bounce_keywords
            ):

                print(f"Bounce found: {subject}")

                # Move to trash/delete
                mail.store(eid, '+FLAGS', '\\Deleted')
                body = ""

                if msg.is_multipart():

                    for part in msg.walk():

                        if part.get_content_type() == "text/plain":

                            try:
                                payload = part.get_payload(
                                    decode=True
                                )

                                if payload:
                                    body += payload.decode(
                                        errors="ignore"
                                    )

                            except Exception:
                                pass

                else:

                    try:
                        payload = msg.get_payload(
                            decode=True
                        )

                        if payload:
                            body = payload.decode(
                                errors="ignore"
                            )

                    except Exception:
                        pass

                emails_found = re.findall(
                    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
                    body
                )

                bounce_addresses.extend(
                    emails_found
                )

    except Exception as e:
        print(f"Error processing email: {e}")

# ====================================
# UNIQUE BOUNCES
# ====================================

unique_bounces = sorted(
    {
        addr.lower()
        for addr in bounce_addresses
        if addr.lower() != EMAIL.lower()
    }
)

print("\n====================================")
print("BOUNCE SUMMARY")
print("====================================")

print(
    f"Total unique bounced emails: "
    f"{len(unique_bounces)}"
)

for addr in unique_bounces:
    print(addr)

# ====================================
# UPDATE EXCEL
# ====================================

print("\nLoading recruiters.xlsx...")

df = pd.read_excel("recruiters_deduplicated.xlsx")

print(
    f"Loaded {len(df)} recruiter records"
)

print("Columns detected:")
print(df.columns.tolist())

if "Status" not in df.columns:
    df["Status"] = ""

updated_count = 0

for bounced_email in unique_bounces:

    mask = (
        df["Email"]
        .astype(str)
        .str.strip()
        .str.lower()
        ==
        bounced_email.strip().lower()
    )

    matches = mask.sum()

    if matches > 0:

        # Overwrite ANY existing status
        df.loc[
            mask,
            "Status"
        ] = "BOUNCED"

        updated_count += matches

        print(
            f"✓ Marked BOUNCED: "
            f"{bounced_email}"
        )

# ====================================
# SAVE UPDATED EXCEL
# ====================================

df.to_excel(
    "recruiters_deduplicated.xlsx",
    index=False
)

print(
    f"\nUpdated {updated_count} records"
)

print(
    "recruiters_deduplicated.xlsx updated successfully"
)
# ====================================
# SAVE BOUNCE LIST
# ====================================

with open(
    "bounced_emails.txt",
    "w"
) as f:

    for addr in unique_bounces:
        f.write(addr + "\n")

print(
    "Saved bounced_emails.txt"
)

mail.logout()

print("\nDone.")