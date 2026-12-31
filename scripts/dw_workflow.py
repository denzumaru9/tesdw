"""Resumable LangGraph task workflow with a persistent SQLite checkpointer."""
import argparse, json, sqlite3
from typing import TypedDict


class TaskState(TypedDict, total=False):
    task_id: str
    task: str
    status: str
    result: str


def run(task: str, task_id: str, database: str = "dw_checkpoints.sqlite3") -> dict:
    try:
        from langgraph.graph import StateGraph, START, END
        from langgraph.checkpoint.sqlite import SqliteSaver
    except ImportError as exc:
        raise RuntimeError("Install langgraph and langgraph-checkpoint-sqlite") from exc

    def plan(state: TaskState) -> TaskState:
        return {"status": "planned", "result": f"Task accepted: {state['task']}"}

    graph = StateGraph(TaskState)
    graph.add_node("plan", plan)
    graph.add_edge(START, "plan")
    graph.add_edge("plan", END)
    conn = sqlite3.connect(database, check_same_thread=False)
    try:
        saver = SqliteSaver(conn)
        saver.setup()
        app = graph.compile(checkpointer=saver)
        config = {"configurable": {"thread_id": task_id}}
        return app.invoke({"task": task, "task_id": task_id, "status": "queued"}, config=config)
    finally:
        conn.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("task")
    p.add_argument("--task-id", required=True)
    p.add_argument("--database", default="dw_checkpoints.sqlite3")
    a = p.parse_args()
    print(json.dumps(run(a.task, a.task_id, a.database), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
