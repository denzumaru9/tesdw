"""Small resumable LangGraph workflow with SQLite checkpointing."""
import argparse, json
from typing import TypedDict


class TaskState(TypedDict, total=False):
    task_id: str
    task: str
    status: str
    result: str


def build_graph(database: str = "dw_checkpoints.sqlite3"):
    try:
        from langgraph.graph import StateGraph, START, END
        from langgraph.checkpoint.sqlite import SqliteSaver
    except ImportError as exc:
        raise RuntimeError("Install optional dependency: pip install -r requirements-capabilities.txt") from exc

    def execute(state: TaskState) -> TaskState:
        # Safe placeholder executor: orchestration/checkpoint works, but no
        # arbitrary shell or repository changes are performed by this node.
        return {"status": "planned", "result": f"Task accepted for executor: {state['task']}"}

    graph = StateGraph(TaskState)
    graph.add_node("execute", execute)
    graph.add_edge(START, "execute")
    graph.add_edge("execute", END)
    saver = SqliteSaver.from_conn_string(database)
    return graph.compile(checkpointer=saver)


def run(task: str, task_id: str, database: str = "dw_checkpoints.sqlite3") -> dict:
    app = build_graph(database)
    config = {"configurable": {"thread_id": task_id}}
    return app.invoke({"task": task, "task_id": task_id, "status": "queued"}, config=config)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("task")
    p.add_argument("--task-id", required=True)
    p.add_argument("--database", default="dw_checkpoints.sqlite3")
    a = p.parse_args()
    print(json.dumps(run(a.task, a.task_id, a.database), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
