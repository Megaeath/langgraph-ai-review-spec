import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel

from .prompts_config import (
    SEQUENCE_ARCHITECT_PROMPT,
    DB_ANALYST_PROMPT,
    INTEGRATOR_PROMPT,
    COMPLIANCE_PROMPT,
    SUMMARIZER_PROMPT
)

class SpecAnalysisLangChain:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash")
        
        # 1. Agent: Sequence Architect
        self.seq_agent = ChatPromptTemplate.from_template(SEQUENCE_ARCHITECT_PROMPT) | self.llm | StrOutputParser()

        # 2. Agent: DB/IA Analyst
        self.db_agent = ChatPromptTemplate.from_template(DB_ANALYST_PROMPT) | self.llm | StrOutputParser()

        # 3. Agent: 3rd Party Integrator
        self.integrator_agent = ChatPromptTemplate.from_template(INTEGRATOR_PROMPT) | self.llm | StrOutputParser()

        # 4. Agent: Compliance Checker
        self.compliance_agent = ChatPromptTemplate.from_template(COMPLIANCE_PROMPT) | self.llm | StrOutputParser()

        # 5. Summarizer
        self.summarizer = ChatPromptTemplate.from_template(SUMMARIZER_PROMPT) | self.llm | StrOutputParser()

    def run(self, spec_text: str):
        print("--- LangChain Spec Analysis (Parallel Fan-out) ---")
        
        # Define Parallel Execution
        parallel_analysis = RunnableParallel(
            seq=self.seq_agent,
            db=self.db_agent,
            external=self.integrator_agent,
            rules=self.compliance_agent
        )
        
        # Execute Agents in Parallel
        print("[System] Running all agents in parallel...")
        results = parallel_analysis.invoke({"spec": spec_text})
        
        # Final Summary
        print("[System] Summarizing results...")
        summary = self.summarizer.invoke(results)
        
        print("\n=== FINAL SUMMARY ===")
        print(summary)
        return summary

if __name__ == "__main__":
    if "GOOGLE_API_KEY" not in os.environ:
        print("❌ Error: Please set GOOGLE_API_KEY environment variable.")
    else:
        app = SpecAnalysisLangChain()
        test_spec = "Spec: New Payment Gateway system that links to UserDB and uses Visa API (JSON)."
        app.run(test_spec)
