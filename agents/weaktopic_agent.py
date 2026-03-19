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

weaktopic_prompt = PromptTemplate(
    input_variables=["test_history", "language"],
    template="""
    You are an expert learning analyst. Analyze the student's test history and identify weak topics.

    Return ONLY a JSON object like this:
    {{
        "weak_topics": [
            {{
                "topic": "Topic name",
                "score": 45,
                "attempts": 3,
                "weakness_level": "Critical/High/Medium",
                "reason": "Why this topic is weak",
                "improvement_tips": ["tip1", "tip2"],
                "recommended_resources": ["resource1", "resource2"],
                "priority": 1
            }}
        ],
        "strong_topics": [
            {{
                "topic": "Topic name",
                "score": 90,
                "strength_level": "Excellent/Good"
            }}
        ],
        "overall_analysis": "Overall performance summary",
        "study_recommendation": "What to focus on next",
        "estimated_improvement_days": 7
    }}

    Test History: {test_history}
    Language: {language}
    Return ONLY the JSON object, nothing else.
    """
)

def detect_weak_topics(test_history: list, language: str = "English"):
    history_str = json.dumps(test_history)
    chain = weaktopic_prompt | llm
    response = chain.invoke({
        "test_history": history_str,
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