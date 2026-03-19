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

# Step 1 - Topic Explain karo
tutor_explain_prompt = PromptTemplate(
    input_variables=["topic", "level", "language"],
    template="""
    You are a friendly AI tutor. Teach the following topic to a student.

    Teaching Style:
    - Start with a simple real life analogy
    - Explain step by step
    - Give code example if applicable
    - End with 3 questions to test understanding
    - Be encouraging and friendly

    Return ONLY a JSON object like this:
    {{
        "explanation": "Full explanation here...",
        "analogy": "Real life analogy...",
        "example": "Code or practical example...",
        "key_points": ["point 1", "point 2", "point 3"],
        "test_questions": [
            {{"question": "Q1?", "answer": "A1"}},
            {{"question": "Q2?", "answer": "A2"}},
            {{"question": "Q3?", "answer": "A3"}}
        ],
        "next_topics": ["topic1", "topic2", "topic3"]
    }}

    Topic: {topic}
    Student Level: {level}
    Language: {language}
    Return ONLY the JSON object, nothing else.
    """
)

# Step 2 - Student ka answer evaluate karo
tutor_evaluate_prompt = PromptTemplate(
    input_variables=["question", "student_answer", "correct_answer", "language"],
    template="""
    You are a friendly AI tutor. Evaluate the student's answer.

    Return ONLY a JSON object like this:
    {{
        "is_correct": true/false,
        "score": 0-10,
        "feedback": "Detailed feedback...",
        "correct_answer": "Full correct answer...",
        "encouragement": "Motivating message..."
    }}

    Question: {question}
    Student Answer: {student_answer}
    Correct Answer: {correct_answer}
    Language: {language}
    Return ONLY the JSON object, nothing else.
    """
)

def tutor_explain(topic: str, level: str = "Beginner", language: str = "English"):
    chain = tutor_explain_prompt | llm
    response = chain.invoke({
        "topic": topic,
        "level": level,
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

def tutor_evaluate(question: str, student_answer: str, correct_answer: str, language: str = "English"):
    chain = tutor_evaluate_prompt | llm
    response = chain.invoke({
        "question": question,
        "student_answer": student_answer,
        "correct_answer": correct_answer,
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