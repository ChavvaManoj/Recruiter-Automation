import pandas as pd

# Read your recruiter file
df = pd.read_excel("recruiters_deduplicated.xlsx")

def get_priority(title):

    title = str(title).lower()

    if "technical recruiter" in title:
        return 5

    if "engineering recruiter" in title:
        return 5

    if "talent acquisition" in title:
        return 4

    if "staffing" in title:
        return 4

    if "recruiter" in title:
        return 4

    if "hr manager" in title:
        return 3

    if "people partner" in title:
        return 3

    if "hr business partner" in title:
        return 3

    if "director" in title:
        return 2

    if "head hr" in title:
        return 2

    if "head people" in title:
        return 2

    if "vp" in title:
        return 1

    if "chief" in title:
        return 1

    return 0

# Add priority column
df["Priority"] = df["Title"].apply(get_priority)

# Sort by priority descending
df = df.sort_values(
    by="Priority",
    ascending=False
)

# Reset row numbers
df = df.reset_index(drop=True)

# Save
df.to_excel(
    "recruiters_prioritized.xlsx",
    index=False
)

print("Done.")
print(df["Priority"].value_counts().sort_index(ascending=False))