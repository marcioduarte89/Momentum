from langgraph.graph import StateGraph, START, END
from momentum.models.state import State
from momentum.agents.parser import parser


def build_momentum_graph():

    graph_builder = StateGraph(State)
    graph_builder.add_node("parser", parser)
    graph_builder.add_edge(START, "parser")
    graph_builder.add_edge("parser", END)

    return graph_builder.compile()
