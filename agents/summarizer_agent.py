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

summarizer_prompt = PromptTemplate(
    input_variables=["notes", "style", "language"],
    template="""
    You are an expert notes summarizer. Summarize the given notes.

    Return ONLY a JSON object like this:
    {{
        "one_line_summary": "Single line summary",
        "short_summary": "2-3 lines summary",
        "key_points": ["point1", "point2", "point3"],
        "important_terms": [
            {{
                "term": "Term name",
                "definition": "Simple definition"
            }}
        ],
        "mind_map": [
            {{
                "main_topic": "Main topic",
                "subtopics": ["subtopic1", "subtopic2"]
            }}
        ],
        "revision_notes": "Quick revision notes in bullet points",
        "difficulty_level": "Easy/Medium/Hard"
    }}

    Notes: {notes}
    Summary Style: {style}
    Language: {language}
    Return ONLY the JSON object, nothing else.
    """
)

def summarize_notes(notes: str, style: str = "Concise", language: str = "English"):
    chain = summarizer_prompt | llm
    response = chain.invoke({
        "notes": notes,
        "style": style,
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