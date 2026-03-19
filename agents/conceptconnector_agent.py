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

conceptconnector_prompt = PromptTemplate(
    input_variables=["topic1", "topic2", "language"],
    template="""
    You are an expert teacher. Find deep connections between two topics.

    Return ONLY a JSON object like this:
    {{
        "topic1": "{topic1}",
        "topic2": "{topic2}",
        "connection_strength": "Strong/Medium/Weak",
        "connections": [
            {{
                "connection_type": "Prerequisite/Related/Applied/Opposite",
                "description": "How they are connected",
                "example": "Real world example"
            }}
        ],
        "learning_path": [
            {{
                "step": 1,
                "topic": "Learn this first",
                "reason": "Why this comes first"
            }}
        ],
        "combined_use_cases": ["use case 1", "use case 2"],
        "key_differences": ["difference 1", "difference 2"],
        "fun_fact": "Interesting fact connecting both topics"
    }}

    Topic 1: {topic1}
    Topic 2: {topic2}
    Language: {language}
    Return ONLY the JSON object, nothing else.
    """
)

def connect_concepts(topic1: str, topic2: str, language: str = "English"):
    chain = conceptconnector_prompt | llm
    response = chain.invoke({
        "topic1": topic1,
        "topic2": topic2,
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