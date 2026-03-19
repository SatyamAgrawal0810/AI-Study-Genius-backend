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

gradepredictor_prompt = PromptTemplate(
    input_variables=["study_data", "language"],
    template="""
    You are an expert academic analyst. Analyze the student's study pattern and predict their grade.

    Return ONLY a JSON object like this:
    {{
        "predicted_grade": "A/B/C/D/F",
        "predicted_percentage": 85,
        "confidence": "High/Medium/Low",
        "grade_breakdown": {{
            "current_performance": 75,
            "study_consistency": 80,
            "improvement_rate": 70,
            "weak_areas_impact": -10
        }},
        "grade_scenarios": [
            {{
                "scenario": "If you study 2 extra hours daily",
                "predicted_grade": "A",
                "predicted_percentage": 90
            }},
            {{
                "scenario": "If current pattern continues",
                "predicted_grade": "B",
                "predicted_percentage": 78
            }},
            {{
                "scenario": "If study time decreases",
                "predicted_grade": "C",
                "predicted_percentage": 65
            }}
        ],
        "key_factors": ["factor1", "factor2"],
        "action_plan": ["action1", "action2", "action3"],
        "motivation_message": "Encouraging message..."
    }}

    Study Data: {study_data}
    Language: {language}
    Return ONLY the JSON object, nothing else.
    """
)

def predict_grade(study_data: dict, language: str = "English"):
    chain = gradepredictor_prompt | llm
    response = chain.invoke({
        "study_data": json.dumps(study_data),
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