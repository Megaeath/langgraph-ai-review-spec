import os
from typing import TypedDict
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI

# Setup Google AI (Assuming environment variable is set)
# os.environ["GOOGLE_API_KEY"] = "your-key"

class LangChainApp:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash") # Cheapest model
        
        # 1. Chain for Writing
        write_prompt = ChatPromptTemplate.from_template("Write a short paragraph about {topic}.")
        self.writer_chain = write_prompt | self.llm | StrOutputParser()
        
        # 2. Chain for Refining (if needed)
        refine_prompt = ChatPromptTemplate.from_template("Rewrite this to be much shorter: {content}")
        self.refiner_chain = refine_prompt | self.llm | StrOutputParser()

    def run(self, topic: str):
        print(f"--- LangChain Flow starting for: {topic} ---")
        
        # Linear Flow
        draft = self.writer_chain.invoke({"topic": topic})
        print(f"Draft: {draft}\n")
        
        # Manual Loop logic in Python
        current_content = draft
        iterations = 0
        while len(current_content) > 100 and iterations < 3:
            print(f"Length {len(current_content)} is too long (>100). Refining...")
            current_content = self.refiner_chain.invoke({"content": current_content})
            iterations += 1
            print(f"Refined: {current_content}\n")
            
        print(f"Final Result: {current_content}")
        return current_content

if __name__ == "__main__":
    if "GOOGLE_API_KEY" not in os.environ:
        print("❌ Error: Please set GOOGLE_API_KEY environment variable.")
        print("Example: export GOOGLE_API_KEY='your-key'")
    else:
        app = LangChainApp()
        app.run("The future of AI in 2025")
