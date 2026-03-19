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

predictor_prompt = PromptTemplate(
    input_variables=["syllabus", "exam_type", "language"],
    template="""
    You are an expert exam analyst. Based on the syllabus predict:

    1. Most likely topics to appear in exam
    2. Expected question types
    3. Marks distribution
    4. High probability questions

    Return ONLY a JSON object like this:
    {{
        "high_probability_topics": [
            {{
                "topic": "Topic name",
                "probability": "90%",
                "reason": "Why this topic is important",
                "expected_marks": 10
            }}
        ],
        "expected_question_types": [
            {{
                "type": "Short Answer",
                "count": 5,
                "marks_each": 2
            }}
        ],
        "predicted_questions": [
            {{
                "question": "Predicted question?",
                "topic": "Related topic",
                "probability": "High/Medium/Low",
                "suggested_answer_points": ["point1", "point2"]
            }}
        ],
        "marks_distribution": {{
            "easy": "30%",
            "medium": "50%",
            "hard": "20%"
        }},
        "last_minute_tips": ["tip1", "tip2", "tip3"]
    }}

    Syllabus: {syllabus}
    Exam Type: {exam_type}
    Language: {language}
    Return ONLY the JSON object, nothing else.
    """
)

def predict_exam(syllabus: str, exam_type: str = "University", language: str = "English"):
    chain = predictor_prompt | llm
    response = chain.invoke({
        "syllabus": syllabus,
        "exam_type": exam_type,
        "language": language
    })
    try:
        text = response.content.strip()
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            return json.loads(match.group())
        return {"error": "Could not parse response"}
    except Exception as e:
        return {"error": str(e)}