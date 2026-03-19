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

flashcard_prompt = PromptTemplate(
    input_variables=["topic", "num_cards", "language"],
    template="""
    You are an expert teacher. Create {num_cards} flashcards for the given topic.

    Rules:
    - Front: Short question or term
    - Back: Clear and concise answer
    - Add difficulty level: Easy/Medium/Hard
    - Add a memory tip for each card

    Return ONLY a JSON array like this:
    [
        {{
            "id": 1,
            "front": "What is ...?",
            "back": "It is ...",
            "difficulty": "Easy",
            "memory_tip": "Remember by ..."
        }}
    ]

    Topic: {topic}
    Language: {language}
    Return ONLY the JSON array, nothing else.
    """
)

def generate_flashcards(topic: str, num_cards: int = 10, language: str = "English"):
    chain = flashcard_prompt | llm
    response = chain.invoke({
        "topic": topic,
        "num_cards": num_cards,
        "language": language
    })

    try:
        text = response.content.strip()
        match = re.search(r'\[.*\]', text, re.DOTALL)
        if match:
            cards = json.loads(match.group())
            return cards
        else:
            return {"error": "Could not parse flashcards"}
    except Exception as e:
        return {"error": str(e)}