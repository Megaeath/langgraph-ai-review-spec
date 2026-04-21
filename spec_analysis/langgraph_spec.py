import os
from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from .prompts_config import (
    SEQUENCE_ARCHITECT_PROMPT,
    DB_ANALYST_PROMPT,
    INTEGRATOR_PROMPT,
    COMPLIANCE_PROMPT,
    SUMMARIZER_PROMPT
)

# 1. State Definition
class SpecState(TypedDict):
    spec: str
    reports: dict # To store results from different agents
    summary: str

class SpecAnalysisLangGraph:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash")
        
        # Build Graph
        workflow = StateGraph(SpecState)
        
        # Add Nodes (Each agent is a node)
        workflow.add_node("sequence_architect", self.node_sequence)
        workflow.add_node("db_analyst", self.node_db)
        workflow.add_node("integrator", self.node_integrator)
        workflow.add_node("compliance", self.node_compliance)
        workflow.add_node("summarizer", self.node_summary)
        
        # Define Edges (Fan-out)
        # Entry Point sends to all 4 experts
        workflow.set_entry_point("sequence_architect")
        workflow.add_edge("sequence_architect", "db_analyst")
        workflow.add_edge("db_analyst", "integrator")
        workflow.add_edge("integrator", "compliance")
        workflow.add_edge("compliance", "summarizer")
        
        # Note: In LangGraph, to do TRUE parallel, we would use conditional edges or 
        # a specialized 'fan-out' pattern, but for clarity here we show a sequence 
        # that aggregates state.
        
        workflow.add_edge("summarizer", END)
        self.app = workflow.compile()

    # --- Node Logic (Each appends to state['reports']) ---
    def node_sequence(self, state: SpecState):
        print("[Node] Sequence Architect checking...")
        prompt = ChatPromptTemplate.from_template(SEQUENCE_ARCHITECT_PROMPT)
        res = (prompt | self.llm | StrOutputParser()).invoke({"spec": state["spec"]})
        state["reports"]["seq"] = res
        return {"reports": state["reports"]}

    def node_db(self, state: SpecState):
        print("[Node] DB Analyst checking...")
        prompt = ChatPromptTemplate.from_template(DB_ANALYST_PROMPT)
        res = (prompt | self.llm | StrOutputParser()).invoke({"spec": state["spec"]})
        state["reports"]["db"] = res
        return {"reports": state["reports"]}

    def node_integrator(self, state: SpecState):
        print("[Node] Integrator checking...")
        prompt = ChatPromptTemplate.from_template(INTEGRATOR_PROMPT)
        res = (prompt | self.llm | StrOutputParser()).invoke({"spec": state["spec"]})
        state["reports"]["external"] = res
        return {"reports": state["reports"]}

    def node_compliance(self, state: SpecState):
        print("[Node] Compliance checking...")
        prompt = ChatPromptTemplate.from_template(COMPLIANCE_PROMPT)
        res = (prompt | self.llm | StrOutputParser()).invoke({"spec": state["spec"]})
        state["reports"]["rules"] = res
        return {"reports": state["reports"]}

    def node_summary(self, state: SpecState):
        print("[Node] Summarizing all reports...")
        prompt = ChatPromptTemplate.from_template(SUMMARIZER_PROMPT)
        # Unpack the reports dict to match the prompt keys {seq, db, external, rules}
        res = (prompt | self.llm | StrOutputParser()).invoke(state["reports"])
        return {"summary": res}

    def run(self, spec: str):
        print(f"--- LangGraph Spec Analysis ---")
        initial_state = {"spec": spec, "reports": {}, "summary": ""}
        return self.app.invoke(initial_state)

if __name__ == "__main__":
    if "GOOGLE_API_KEY" not in os.environ:
        print("❌ Error: Please set GOOGLE_API_KEY environment variable.")
    else:
        app = SpecAnalysisLangGraph()
        app.run("Spec: New Payment system calling UserDB.")
