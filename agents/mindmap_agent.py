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

mindmap_prompt = PromptTemplate(
    input_variables=["topic", "language"],
    template="""
    You are an expert teacher. Create a detailed mind map for the given topic.

    Return ONLY a JSON object like this:
    {{
        "topic": "Main topic",
        "color": "#6366F1",
        "children": [
            {{
                "topic": "Subtopic 1",
                "color": "#22C55E",
                "children": [
                    {{
                        "topic": "Detail 1",
                        "color": "#F59E0B",
                        "children": []
                    }},
                    {{
                        "topic": "Detail 2",
                        "color": "#F59E0B",
                        "children": []
                    }}
                ]
            }},
            {{
                "topic": "Subtopic 2",
                "color": "#EC4899",
                "children": [
                    {{
                        "topic": "Detail 1",
                        "color": "#F59E0B",
                        "children": []
                    }}
                ]
            }}
        ]
    }}

    Topic: {topic}
    Language: {language}
    Return ONLY the JSON object, nothing else.
    Make it detailed with at least 4 subtopics and 3 details each.
    """
)

def generate_mindmap(topic: str, language: str = "English"):
    chain = mindmap_prompt | llm
    response = chain.invoke({
        "topic": topic,
        "language": language
    })
    try:
        text = response.content.strip()
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            return json.loads(match.group())
        return {"error": "Could not parse mindmap"}
    except Exception as e:
        return {"error": str(e)}