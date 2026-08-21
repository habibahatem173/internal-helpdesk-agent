from src.agent.AgentState import AgentState
from src.agent.research import research
from src.agent.planner import planner
from src.agent.drafter import drafter
from src.agent.classifier import classifier
from src.agent.critic import critic
from src.agent.decision import decision
from langgraph.graph import StateGraph, START, END

def build_graph():
    builder = StateGraph(AgentState)
    for name, fn in [("planner", planner), ("classifier", classifier),
                    ("research", research),("drafter", drafter), 
                    ("critic", critic), ("decision", decision)]:
        builder.add_node(name, fn)

    builder.add_edge(START, "planner")
    builder.add_edge("planner", "classifier")
    builder.add_edge("classifier", "research")
    builder.add_edge("research", "drafter")
    builder.add_edge("drafter", "critic")
    builder.add_edge("critic", "decision")
    builder.add_edge("decision", END) ##########
    # builder.add_edge("decision", "------")
    # builder.add_edge("--------", END)
    
    # builder.add_conditional_edges("decision", decision, {"retry": "planner", "approved": "-----"}) #######

    system = builder.compile()
    print("Graph compiled \u2713")


build_graph()

#     initial = {"goal": "AI code-assistant market", "iteration": 0,
#            "completed_tasks": [], "findings": "", "sources": [],
#            "quality_score": 0.0, "critique": "", "report": {}}

# final = system.invoke(initial)