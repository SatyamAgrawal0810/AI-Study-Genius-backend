from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os

load_dotenv()

llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.3-70b-versatile",  # Best free model
    temperature=0.7
)

response = llm.invoke("Hello! Are you working?")
print(response.content)