from src.agent.state import AgentState
from src.agent.nodes.retriever_node import research
from src.agent.nodes.planner import planner
from src.agent.nodes.drafter import drafter
from src.agent.nodes.classifier import classifier
from src.agent.nodes.critic import critic
from src.agent.routers import decision, route_after_security_guard, route_after_human_approval, route_after_allow_list
from src.agent.nodes.security_guard_node import security_guard
from src.agent.nodes.human_approval import human_approval
from src.agent.nodes.allowed_list_node import security_allow_list
from src.agent.nodes.send_node import send_email
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

def build_graph():
    builder = StateGraph(AgentState)
    for name, fn in [("planner", planner), ("classifier", classifier),
                    ("research", research),("security_guard", security_guard),
                    ("drafter", drafter), ("human_approval", human_approval),
                    ("critic", critic), ("security_allow_list", security_allow_list),
                    ("send_email", send_email)]:
        builder.add_node(name, fn)

    builder.add_edge(START, "classifier")
    builder.add_edge("classifier", "planner")
    builder.add_edge("planner", "research")
    builder.add_edge("research", "security_guard")
    builder.add_conditional_edges("security_guard", route_after_security_guard, {"Blocked": END, "Approved": "drafter"}) 
    builder.add_edge("drafter", "critic")
    builder.add_conditional_edges("critic", decision, {"Retry": "planner", "Approved": "human_approval"}) 
    builder.add_conditional_edges("human_approval", route_after_human_approval, {"Retry": "planner", "Approved": "security_allow_list"})
    builder.add_conditional_edges("security_allow_list", route_after_allow_list, {"Blocked": END, "Approved": "send_email"}) 
    builder.add_edge("send_email", END)
    
    checkpointer = MemorySaver()
    system = builder.compile(checkpointer=checkpointer)
    print("Graph compiled \u2713")
    return system



# graph = build_graph()

# initial_state = {
# "request": "user_email: alex.smith@company.com, Hi, I locked my laptop after entering the wrong password three times. How do I unlock my account?",
# "search_query": "",
# "iteration": 0,
# "classification": "",
# "draft": {},
# "quality_score": 0.0,
# "findings": [],
# "security_status": "Pending",
# "decision_flag": False,
# "critique": [],
# }

# graph.invoke(initial_state)


