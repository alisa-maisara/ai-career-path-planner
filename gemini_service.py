# gemini_service.py
"""
Calls the Gemini API to generate a learning roadmap from the skill-gap report.
The API key is read from the GEMINI_API_KEY environment variable (or a local
.env file). Never hardcode the key in the source code.
"""
import os
import time

from google import genai
from google.genai import types

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # python-dotenv is optional; a normal environment variable also works
    pass


def ask_gemini_for_roadmap(job_title, report_payload):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return ("No Gemini API key found.\n\n"
                "Create a file named .env next to main.py and add this line:\n"
                "GEMINI_API_KEY=your_key_here\n\n"
                "Then restart the app.")

    client = genai.Client(api_key=api_key)

    system_instruction = (
        "You are an expert career coach. Provide a short, structured learning roadmap. "
        "CRITICAL: Do NOT use any Markdown formatting syntax. Do NOT use asterisks like '**' or symbols like '###' or '####'. "
        "Use simple plain text line breaks and standard dashes '-' for bullet points. "
        "For web links, just output them as simple clear text like: Platform Name: URL, do not hide them in markdown bracket links."
    )

    breakdown = report_payload.get("skill_breakdown", report_payload)
    gap_details = []
    for skill, data in breakdown.items():
        if isinstance(data, dict):
            gap_details.append(
                f"{skill} (Rating: {data.get('rating')}/5, Gap: {data.get('gap')}, Priority: {data.get('priority')})")
        else:
            gap_details.append(f"{skill} (Score: {data}/5)")

    gap_summary = ", ".join(gap_details)
    user_prompt = f"Create a short tailored learning roadmap for a target role of {job_title}. Focus on addressing these identified gaps: {gap_summary}."

    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    tools=[{"google_search": {}}],
                    temperature=0.7,
                ),
            )
            return response.text
        except Exception as e:
            if "503" in str(e) and attempt < max_retries - 1:
                time.sleep(2)
                continue
            return f"The AI server is currently overloaded or unavailable.\n\nError: {e}"
