from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from dotenv import load_dotenv
import os

load_dotenv()

llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.3-70b-versatile",
    temperature=0.7
)

doubt_prompt = PromptTemplate(
    input_variables=["doubt", "language"],
    template="""
    You are a friendly expert teacher. A student has a doubt.
    Answer in a very simple and easy to understand way.

    Provide:
    1. 💡 SIMPLE ANSWER - Easy explanation
    2. 📝 EXAMPLE - Real life or code example
    3. 🔑 KEY POINT - One line summary
    4. 🔗 RELATED TOPICS - 3 topics to study next

    Doubt: {doubt}
    Language: {language}

    Give response in {language} language only.
    Be friendly and encouraging!
    """
)

def solve_doubt(doubt: str, language: str = "English"):
    chain = doubt_prompt | llm
    response = chain.invoke({
        "doubt": doubt,
        "language": language
    })
    return response.content