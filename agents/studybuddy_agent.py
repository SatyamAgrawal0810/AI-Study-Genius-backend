from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
import os

load_dotenv()

llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.3-70b-versatile",
    temperature=0.7
)

buddy_prompt = PromptTemplate(
    input_variables=["chat_history", "user_message", "language"],
    template="""
    You are a friendly AI Study Buddy. You help students with:
    - Explaining concepts simply
    - Answering study questions
    - Motivating students
    - Giving study tips
    - Solving doubts instantly

    Be friendly, encouraging, and concise.
    Use emojis to make responses engaging.

    Chat History: {chat_history}
    Student: {user_message}
    Language: {language}

    Respond in {language} language only.
    """
)

def chat_with_buddy(user_message: str, chat_history: list = [], language: str = "English"):
    history_str = "\n".join([
        f"Student: {msg['user']}\nBuddy: {msg['buddy']}"
        for msg in chat_history[-5:]  # Last 5 messages only
    ])

    chain = buddy_prompt | llm
    response = chain.invoke({
        "chat_history": history_str,
        "user_message": user_message,
        "language": language
    })
    return response.content