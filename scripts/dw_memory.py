"""Persistent memory adapter using Mem0; memory is scoped by user_id."""
import argparse, json


class Mem0Store:
    def __init__(self, config: dict | None = None):
        try:
            from mem0 import Memory
        except ImportError as exc:
            raise RuntimeError("Install optional dependency: pip install -r requirements-capabilities.txt") from exc
        self.memory = Memory.from_config(config) if config else Memory()

    def add(self, text: str, user_id: str) -> dict:
        if not user_id.strip():
            raise ValueError("user_id is required for tenant isolation")
        return self.memory.add(text, user_id=user_id)

    def search(self, query: str, user_id: str) -> dict:
        if not user_id.strip():
            raise ValueError("user_id is required for tenant isolation")
        return self.memory.search(query, user_id=user_id)

    def delete(self, memory_id: str) -> dict:
        if not memory_id.strip():
            raise ValueError("memory_id is required")
        return self.memory.delete(memory_id)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("add", "search", "delete"))
    p.add_argument("--user-id", default="")
    p.add_argument("--text", default="")
    p.add_argument("--memory-id", default="")
    a = p.parse_args()
    store = Mem0Store()
    if a.action == "add":
        result = store.add(a.text, a.user_id)
    elif a.action == "search":
        result = store.search(a.text, a.user_id)
    else:
        result = store.delete(a.memory_id)
    print(json.dumps(result, ensure_ascii=False, default=str, indent=2))


if __name__ == "__main__":
    main()
