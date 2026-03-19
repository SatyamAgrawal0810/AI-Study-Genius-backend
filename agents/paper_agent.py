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

paper_prompt = PromptTemplate(
    input_variables=["paper", "language"],
    template="""
    You are an expert teacher. Analyze the following previous year question paper and provide:

    1. 🔥 IMPORTANT QUESTIONS - Most likely to come again
    2. 📚 TOPIC WISE NOTES - Notes based on questions asked
    3. 📊 TOPIC FREQUENCY - Which topics appear most
    4. 💡 EXAM TIPS - How to prepare based on this paper
    5. ⭐ PRIORITY LIST - Topics to study first (High/Medium/Low)

    Question Paper: {paper}
    Language: {language}

    Give response in {language} language only.
    Format response in a clean, structured way.
    """
)

def analyze_paper(paper: str, language: str = "English"):
    chain = paper_prompt | llm
    response = chain.invoke({
        "paper": paper,
        "language": language
    })
    return response.content