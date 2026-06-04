from langchain_ollama import OllamaLLM
from config import LLM_MODEL

llm = OllamaLLM(
    model=LLM_MODEL
)