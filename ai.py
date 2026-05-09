
from groq import Groq
import json
from dotenv import load_dotenv
import os

load_dotenv()

# Create Groq client
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

def analyze_resume(resume_text, user_goal):

    # Reduce token usage
    resume_text = resume_text[:4000]

    prompt = f"""
    You are a senior software engineer and hiring manager.

    Evaluate the resume based on the user's goal.

    User goal: "{user_goal}"

    STRICT RULES:
    - Extract only relevant skills
    - Remove irrelevant tools
    - Identify missing skills
    - Generate roadmap
    - Generate interview questions

    Return ONLY valid JSON:

    {{
        "skills": [],
        "missing_skills": [],
        "roadmap": [],
        "interview_questions": []
    }}

    Resume:
    {resume_text}
    """

    try:

        response = client.chat.completions.create(

            model="llama-3.1-8b-instant",

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.4
        )

        content = response.choices[0].message.content.strip()

        # Remove markdown formatting
        content = content.replace(
            "```json", ""
        ).replace(
            "```", ""
        )

        # Extract JSON
        start = content.find("{")
        end = content.rfind("}") + 1

        json_text = content[start:end]

        return json.loads(json_text)

    except Exception as e:

        return {
            "skills": [],
            "missing_skills": [],
            "roadmap": [],
            "interview_questions": [],
            "error": str(e)
        }