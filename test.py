import requests

candidate_profile = """
- 2 years experience in software engineering
- Skills: Python, React, AWS, REST APIs
- Interested in: AI/ML, cloud infrastructure, scalable systems
- Currently: Backend developer at a mid-size startup
"""

prompt = f"""You are an expert recruiter copywriter. Write exactly ONE sentence for a cold outreach email, written AS the candidate introducing why they are interested in this company.

Company: IBM
Candidate Profile: {candidate_profile}

SENTENCE REQUIREMENTS:
- Length: Strictly 15–25 words
- Tone: Professional, authentic, conversational — NOT generic or salesy
- Voice: First person ("I") — written AS the candidate, like they wrote it themselves
- Focus: Connect the candidate's background/interests to what THIS company is doing right now
- It should sound like a human wrote it, not a bot
- Format: Return ONLY the sentence — no options, no explanation

AVOID at all costs:
- Second person ("you", "your") — never address anyone
- Clichés: "cutting-edge", "world-class", "fast-paced", "passionate", "dynamic"
- Generic sentences that could apply to any candidate or any company
- Starting with "I am" or "I have"
- Starting with an emotion/adjective word like "Excited", "Thrilled", "Passionate", "Eager"
- Greetings or sign-offs
OUTPUT: One sentence. Nothing else."""

response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "qwen2.5-coder:7b",
        "prompt": prompt,
        "stream": False
    }
)

print(response.json()["response"])