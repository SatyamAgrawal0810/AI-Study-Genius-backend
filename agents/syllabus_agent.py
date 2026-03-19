from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate  # ← yeh change karo
from dotenv import load_dotenv
import os

load_dotenv()

llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.3-70b-versatile",
    temperature=0.7
)

syllabus_prompt = PromptTemplate(
    input_variables=["syllabus", "language"],
    template="""
    You are an expert teacher. Analyze the following syllabus and provide:

    1. 📚 NOTES - Detailed notes for each topic
    2. ❓ QUESTIONS - 5 important questions per topic
    3. 🎯 KEY POINTS - Most important points to remember
    4. 📊 DIFFICULTY - Easy/Medium/Hard for each topic

    Syllabus: {syllabus}
    Language: {language}

    Give response in {language} language only.
    Format response in a clean, structured way.
    """
)

def analyze_syllabus(syllabus: str, language: str = "English"):
    chain = syllabus_prompt | llm
    response = chain.invoke({
        "syllabus": syllabus,
        "language": language
    })
    return response.content