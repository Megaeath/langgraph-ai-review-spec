import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

class LangChainHandoff:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash")
        
        # Agent 1: Coder
        coder_prompt = ChatPromptTemplate.from_template(
            "You are a coder. Write a simple Python function to {task}. "
            "Feedback from reviewer: {feedback}"
        )
        self.coder_chain = coder_prompt | self.llm | StrOutputParser()
        
        # Agent 2: Reviewer
        reviewer_prompt = ChatPromptTemplate.from_template(
            "You are a reviewer. Check if this code has docstrings and comments: {code}. "
            "If it lacks them, say 'REJECT' and give feedback. If it's good, say 'PASS'."
        )
        self.reviewer_chain = reviewer_prompt | self.llm | StrOutputParser()

    def run(self, task: str):
        print(f"--- LangChain Multi-Agent Handoff: {task} ---")
        
        code = ""
        feedback = "None"
        max_attempts = 3
        
        for i in range(max_attempts):
            print(f"\n[Attempt {i+1}] Coder is working...")
            code = self.coder_chain.invoke({"task": task, "feedback": feedback})
            print(f"Code Generated:\n{code}")
            
            print("\n[Reviewer] Checking work...")
            review = self.reviewer_chain.invoke({"code": code})
            print(f"Review Result: {review}")
            
            if "PASS" in review.upper():
                print("\n✅ Final code passed!")
                return code
            else:
                print("\n❌ Rejected. Sending back to Coder.")
                feedback = review # feedback used in next loop iteration
        
        print("\n⚠️ Failed to pass review after max attempts.")
        return code

if __name__ == "__main__":
    if "GOOGLE_API_KEY" not in os.environ:
        print("❌ Error: Please set GOOGLE_API_KEY environment variable.")
    else:
        app = LangChainHandoff()
        app.run("calculate factorial")
