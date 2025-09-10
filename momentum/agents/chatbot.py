from langgraph.graph import StateGraph, START, END
from momentum.models.state import State
from momentum.models.llm import get_llm


def build_chatbot_graph():
    llm = get_llm()

    def chatbot(state: State):
        response = llm.invoke(state["messages"])
        return {"messages": [response]}

    graph_builder = StateGraph(State)
    graph_builder.add_node("chatbot", chatbot)
    graph_builder.add_edge(START, "chatbot")
    graph_builder.add_edge("chatbot", END)

    return graph_builder.compile()
