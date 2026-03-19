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

topic_prompt = PromptTemplate(
    input_variables=["topic", "language"],
    template="""
    You are an expert teacher. For the given topic provide:

    1. 📚 DETAILED NOTES - Complete notes on the topic
    2. ❓ PRACTICE QUESTIONS - 5 questions to test understanding
    3. 🗺️ ROADMAP - Step by step learning path
    4. 🎥 VIDEO TOPICS - 5 specific topics to search on YouTube
    5. 📖 KEY CONCEPTS - Most important concepts to remember
    6. 💡 REAL WORLD USE - Where this topic is used in real life
    7. ⏱️ TIME NEEDED - How many days to master this topic

    Topic: {topic}
    Language: {language}

    Give response in {language} language only.
    Format response in a clean structured way.
    """
)

def analyze_topic(topic: str, language: str = "English"):
    chain = topic_prompt | llm
    response = chain.invoke({
        "topic": topic,
        "language": language
    })
    return response.content