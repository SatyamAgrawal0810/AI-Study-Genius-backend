from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
import os
import json
import re

load_dotenv()

llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.3-70b-versatile",
    temperature=0.7
)

planner_prompt = PromptTemplate(
    input_variables=["syllabus", "exam_date", "daily_hours", "language"],
    template="""
    You are an expert study planner. Create a day by day study plan.

    Rules:
    - Divide syllabus topics across available days
    - Include revision days
    - Include mock test days
    - Daily tasks should match available hours
    - Last 2 days should be revision only

    Return ONLY a JSON array like this:
    [
        {{
            "day": 1,
            "date": "Day 1",
            "topics": ["Topic 1", "Topic 2"],
            "tasks": ["Read notes", "Solve 10 questions"],
            "hours": 3,
            "type": "Study"
        }}
    ]

    Syllabus: {syllabus}
    Exam Date: {exam_date}
    Daily Study Hours: {daily_hours}
    Language: {language}

    Return ONLY the JSON array, nothing else.
    """
)

def generate_plan(syllabus: str, exam_date: str, daily_hours: int = 4, language: str = "English"):
    chain = planner_prompt | llm
    response = chain.invoke({
        "syllabus": syllabus,
        "exam_date": exam_date,
        "daily_hours": daily_hours,
        "language": language
    })

    try:
        text = response.content.strip()
        match = re.search(r'\[.*\]', text, re.DOTALL)
        if match:
            plan = json.loads(match.group())
            return plan
        else:
            return {"error": "Could not parse plan"}
    except Exception as e:
        return {"error": str(e)}