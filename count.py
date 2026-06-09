import pandas as pd

old_df = pd.read_excel("recruiters.xlsx")
new_df = pd.read_excel("recruiters_deduplicated.xlsx")

old_emails = set(
    old_df["Email"].astype(str).str.lower().str.strip()
)

duplicates = new_df[
    new_df["Email"]
    .astype(str)
    .str.lower()
    .str.strip()
    .isin(old_emails)
]

print(f"Duplicate emails: {len(duplicates)}")