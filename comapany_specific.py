import pandas as pd
import requests

EXCEL_FILE = "88_mails.xlsx"
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5-coder:7b"

df = pd.read_excel(EXCEL_FILE)
print(f"Loaded {len(df)} rows")
print(df.columns.tolist())

if "CompanySpecific" not in df.columns:
    df["CompanySpecific"] = ""

df["CompanySpecific"] = df["CompanySpecific"].fillna("").astype(str)

generated = 0

for index, row in df.iterrows():
    company = str(row["Company"]).strip()
    existing = str(row["CompanySpecific"]).strip()

    if existing and existing.lower() != "nan":
        continue

    prompt = f"""You are writing one sentence of a cold outreach email AS a software engineer candidate.

Company: {company}

STRICT RULES:
- Start with exactly: "I am particularly interested in {company}'s"
- Continue with what THIS company is known for: their technology, products, cloud, AI, enterprise software, or engineering work
- End the sentence naturally after 12–20 words total
- Do NOT mention the candidate's skills, background, or experience
- Do NOT use: cutting-edge, world-class, fast-paced, dynamic, transforming, aligns perfectly, passionate
- Do NOT make up specific facts — only use what can reasonably be inferred from the company name
- Return ONLY the sentence, nothing else

EXAMPLES:
IBM → I am particularly interested in IBM's work in enterprise AI, cloud platforms, and large-scale digital transformation.
EPAM → I am particularly interested in EPAM's engineering-first culture and focus on building complex digital products.
Accenture → I am particularly interested in Accenture's work helping global organizations modernize through technology.
Cognizant → I am particularly interested in Cognizant's digital engineering practice and enterprise software delivery at scale.

OUTPUT: One sentence only. No explanation. No quotes."""

    print(f"\nGenerating for {company}...")

    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": MODEL, "prompt": prompt, "stream": False}
        )

        print(f"Status: {response.status_code}")
        result = response.json()

        if "error" in result:
            print(f"ERROR: {result['error']}")
            continue

        text = result.get("response", "").strip()

        if not text:
            print("No response generated")
            continue

        # Clean up
        text = text.replace('"', '').replace("\n", " ").strip()

        # Safety check — force correct start if model drifts
        if not text.lower().startswith("i am particularly interested in"):
            text = f"I am particularly interested in {company}'s {text.lstrip('I am particularly interested in').strip()}"

        print(f"Generated: {text}")

        df.at[index, "CompanySpecific"] = text
        df.to_excel(EXCEL_FILE, index=False)
        generated += 1
        print(f"Saved ({generated})")

    except Exception as e:
        print(f"ERROR processing {company}: {e}")

print(f"\nFinished. Generated {generated} lines.")