import os
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# 1. Define State
class AgentState(TypedDict):
    topic: str
    content: str
    iterations: int

class LangGraphApp:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash")
        
        # Define the Graph
        workflow = StateGraph(AgentState)
        
        # Define Nodes
        workflow.add_node("writer", self.node_writer)
        workflow.add_node("refiner", self.node_refiner)
        
        # Set Entry Point
        workflow.set_entry_point("writer")
        
        # Add Conditional Edges
        workflow.add_conditional_edges(
            "writer",
            self.should_refine,
            {
                "continue": "refiner",
                "end": END
            }
        )
        
        workflow.add_conditional_edges(
            "refiner",
            self.should_refine,
            {
                "continue": "refiner", # Loop back to itself or another node
                "end": END
            }
        )
        
        self.app = workflow.compile()

    # --- Node Functions ---
    def node_writer(self, state: AgentState):
        prompt = ChatPromptTemplate.from_template("Write a short paragraph about {topic}.")
        chain = prompt | self.llm | StrOutputParser()
        content = chain.invoke({"topic": state["topic"]})
        return {"content": content, "iterations": 0}

    def node_refiner(self, state: AgentState):
        print(f"Refining content (Length: {len(state['content'])})...")
        prompt = ChatPromptTemplate.from_template("Rewrite this to be much shorter: {content}")
        chain = prompt | self.llm | StrOutputParser()
        content = chain.invoke({"content": state["content"]})
        return {"content": content, "iterations": state["iterations"] + 1}

    # --- Router Function ---
    def should_refine(self, state: AgentState):
        if len(state["content"]) > 100 and state["iterations"] < 3:
            return "continue"
        return "end"

    def run(self, topic: str):
        print(f"--- LangGraph Flow starting for: {topic} ---")
        initial_state = {"topic": topic, "content": "", "iterations": 0}
        final_state = self.app.invoke(initial_state)
        print(f"Final Result: {final_state['content']}")
        return final_state

if __name__ == "__main__":
    if "GOOGLE_API_KEY" not in os.environ:
        print("❌ Error: Please set GOOGLE_API_KEY environment variable.")
    else:
        app = LangGraphApp()
        app.run("The history of Ramen")
