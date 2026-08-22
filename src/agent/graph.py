from src.agent.state import AgentState
from src.agent.nodes.retriever_node import research
from src.agent.nodes.planner import planner
from src.agent.nodes.drafter import drafter
from src.agent.nodes.classifier import classifier
from src.agent.nodes.critic import critic
from src.agent.routers import decision, route_after_security_guard
from src.agent.nodes.security_guard_node import security_guard
from langgraph.graph import StateGraph, START, END

def build_graph():
    builder = StateGraph(AgentState)
    for name, fn in [("planner", planner), ("classifier", classifier),
                    ("research", research),("security_guard", security_guard),
                    ("drafter", drafter), 
                    ("critic", critic)]:
        builder.add_node(name, fn)

    builder.add_edge(START, "planner")
    builder.add_edge("planner", "classifier")
    builder.add_edge("classifier", "research")
    builder.add_edge("research", "security_guard")
    builder.add_edge("security_guard", "drafter")
    builder.add_edge("drafter", "critic")
    builder.add_edge("critic", END) ##########
    # builder.add_edge("decision", "------")
    # builder.add_edge("-------", "------")
    # builder.add_edge("--------", END)
    
    builder.add_conditional_edges("critic", decision, {"Retry": "planner", "Approved": END}) #######
    builder.add_conditional_edges("security_guard", route_after_security_guard, {"Blocked": END, "Approved": "drafter"}) 

    system = builder.compile()
    print("Graph compiled \u2713")
    return system


system = build_graph()

initial_state = {
"request": "Hi, I locked my laptop after entering the wrong password three times. How do I unlock my account?",
# "user_email": "alex.smith@company.com",
"iteration": 0,
"classification": "",
"draft": {},
"quality_score": 0.0,
"findings": "",
"security_status": "Pending",
"decision_flag": False
}

final = system.invoke(initial_state)