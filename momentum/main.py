#from momentum.agents.chatbot import build_chatbot_graph
from momentum.state.graph import build_momentum_graph
# import argparse
# from momentum.db import init_db, SessionLocal
# from momentum.models import Activity
# from momentum.parser import read_csv_and_parse
from sqlalchemy.exc import SQLAlchemyError

def main():

    graph = build_momentum_graph()

    graph.invoke({})

    #graph = build_chatbot_graph()
    #user_input = input("Enter a message: ")
    #state = graph.invoke({"messages": [{"role": "user", "content": user_input}]})
    #print(state["messages"][-1].content)

# every python file has a built-in variable called __name__
# If you run the file directly (e.g. python momentum/main.py), Python sets __name__ = "__main__".
# If you import the file as a module (e.g. import momentum.main), then __name__ is set to the module’s name ("simpleagent.main").
if __name__ == "__main__":
    main()