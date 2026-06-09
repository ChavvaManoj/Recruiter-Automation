import pandas as pd

old_df = pd.read_excel("recruiters.xlsx")
new_df = pd.read_excel("recruiters_1800.xlsx")

old_emails = set(
    old_df["Email"]
    .astype(str)
    .str.strip()
    .str.lower()
)

filtered_df = new_df[
    ~new_df["Email"]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(old_emails)
]

print(f"Old file: {len(old_df)}")
print(f"New file: {len(new_df)}")
print(f"After removing duplicates: {len(filtered_df)}")

filtered_df.to_excel(
    "recruiters_deduplicated.xlsx",
    index=False
)

print("Saved recruiters_deduplicated.xlsx")