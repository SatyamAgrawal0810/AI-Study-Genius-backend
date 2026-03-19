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

# Interview questions generate karo
interview_prompt = PromptTemplate(
    input_variables=["topic", "level", "num_questions", "language"],
    template="""
    You are an expert interviewer. Generate interview questions for the topic.

    Return ONLY a JSON object like this:
    {{
        "topic": "{topic}",
        "level": "{level}",
        "questions": [
            {{
                "id": 1,
                "question": "Interview question?",
                "type": "Technical/Behavioral/Conceptual",
                "difficulty": "Easy/Medium/Hard",
                "hints": ["hint1", "hint2"],
                "ideal_answer": "Ideal answer points...",
                "follow_up": "Follow up question?"
            }}
        ],
        "tips": ["tip1", "tip2", "tip3"]
    }}

    Topic: {topic}
    Level: {level}
    Number of Questions: {num_questions}
    Language: {language}
    Return ONLY the JSON object, nothing else.
    """
)

# Student answer evaluate karo
evaluate_prompt = PromptTemplate(
    input_variables=["question", "ideal_answer", "student_answer", "language"],
    template="""
    You are an expert interviewer. Evaluate the student's interview answer.

    Return ONLY a JSON object like this:
    {{
        "score": 0-10,
        "grade": "A/B/C/D/F",
        "strengths": ["strength1", "strength2"],
        "improvements": ["improvement1", "improvement2"],
        "detailed_feedback": "Detailed feedback...",
        "ideal_answer_summary": "What a perfect answer looks like...",
        "encouragement": "Motivating message..."
    }}

    Question: {question}
    Ideal Answer: {ideal_answer}
    Student Answer: {student_answer}
    Language: {language}
    Return ONLY the JSON object, nothing else.
    """
)

def generate_interview(topic: str, level: str = "Beginner", num_questions: int = 5, language: str = "English"):
    chain = interview_prompt | llm
    response = chain.invoke({
        "topic": topic,
        "level": level,
        "num_questions": num_questions,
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

def evaluate_answer(question: str, ideal_answer: str, student_answer: str, language: str = "English"):
    chain = evaluate_prompt | llm
    response = chain.invoke({
        "question": question,
        "ideal_answer": ideal_answer,
        "student_answer": student_answer,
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