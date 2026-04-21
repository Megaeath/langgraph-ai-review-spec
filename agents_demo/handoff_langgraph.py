import os
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# 1. State Definition
class TeamState(TypedDict):
    task: str
    code: str
    feedback: str
    attempts: int

class LangGraphHandoff:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash")
        
        # Build Graph
        workflow = StateGraph(TeamState)
        
        # Add Nodes
        workflow.add_node("coder", self.coder_node)
        workflow.add_node("reviewer", self.reviewer_node)
        
        # Set Handoffs
        workflow.set_entry_point("coder")
        workflow.add_edge("coder", "reviewer") # Coder always hands off to Reviewer
        
        # Conditional Edge: Reviewer -> Coder (Rejection) OR Reviewer -> END (Success)
        workflow.add_conditional_edges(
            "reviewer",
            self.decide_next_step,
            {
                "revise": "coder",
                "complete": END
            }
        )
        
        self.app = workflow.compile()

    # --- Node Logic ---
    def coder_node(self, state: TeamState):
        print("\n[Node: Coder] Writing code...")
        prompt = ChatPromptTemplate.from_template(
            "Write Python code for: {task}. Prev feedback: {feedback}"
        )
        chain = prompt | self.llm | StrOutputParser()
        code = chain.invoke({"task": state["task"], "feedback": state["feedback"]})
        return {"code": code, "attempts": state["attempts"] + 1}

    def reviewer_node(self, state: TeamState):
        print("[Node: Reviewer] Checking code...")
        prompt = ChatPromptTemplate.from_template(
            "Review this code: {code}. If it lacks comments, say REJECT + reason. Else PASSED."
        )
        chain = prompt | self.llm | StrOutputParser()
        review = chain.invoke({"code": state["code"]})
        return {"feedback": review}

    # --- Router Logic ---
    def decide_next_step(self, state: TeamState):
        if "REJECT" in state["feedback"].upper() and state["attempts"] < 3:
            print(f"❌ Result: Rejected. Sending back to Coder (Attempt {state['attempts']})")
            return "revise"
        
        print("✅ Result: Passed or Max attempts reached.")
        return "complete"

    def run(self, task: str):
        print(f"--- LangGraph Multi-Agent Handoff: {task} ---")
        initial_state = {"task": task, "code": "", "feedback": "None", "attempts": 0}
        return self.app.invoke(initial_state)

if __name__ == "__main__":
    if "GOOGLE_API_KEY" not in os.environ:
        print("❌ Error: Please set GOOGLE_API_KEY environment variable.")
    else:
        app = LangGraphHandoff()
        app.run("write a prime number checker")
