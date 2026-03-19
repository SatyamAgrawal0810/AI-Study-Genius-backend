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

mcq_prompt = PromptTemplate(
    input_variables=["topic", "num_questions", "difficulty", "language"],
    template="""
    You are an expert teacher. Generate {num_questions} MCQ questions for the topic.

    Rules:
    - Each question must have 4 options (A, B, C, D)
    - Clearly mention the correct answer
    - Add a brief explanation for the correct answer
    - Difficulty level: {difficulty}

    Return ONLY a JSON array like this:
    [
        {{
            "question": "What is ...?",
            "options": {{
                "A": "Option 1",
                "B": "Option 2",
                "C": "Option 3",
                "D": "Option 4"
            }},
            "correct_answer": "A",
            "explanation": "Because ..."
        }}
    ]

    Topic: {topic}
    Language: {language}
    Return ONLY the JSON array, nothing else.
    """
)

def generate_mcq(topic: str, num_questions: int = 5, difficulty: str = "Medium", language: str = "English"):
    chain = mcq_prompt | llm
    response = chain.invoke({
        "topic": topic,
        "num_questions": num_questions,
        "difficulty": difficulty,
        "language": language
    })

    # JSON extract karo response se
    try:
        # Clean response
        text = response.content.strip()
        # JSON array dhundo
        match = re.search(r'\[.*\]', text, re.DOTALL)
        if match:
            questions = json.loads(match.group())
            return questions
        else:
            return {"error": "Could not parse questions"}
    except Exception as e:
        return {"error": str(e)}