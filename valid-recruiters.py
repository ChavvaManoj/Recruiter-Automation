import pandas as pd

df = pd.read_excel("recruiters.xlsx")

valid = df[df["Status"] == "SENT"]

valid.to_excel(
    "valid_recruiters.xlsx",
    index=False
)

print(len(valid))