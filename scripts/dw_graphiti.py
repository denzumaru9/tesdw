"""Temporal knowledge graph adapter using Graphiti."""
import argparse, asyncio, json, os
from datetime import datetime, timezone


async def add_episode(name: str, body: str, source: str = "dw"):
    try:
        from graphiti_core import Graphiti
    except ImportError as exc:
        raise RuntimeError("Install optional dependency: pip install -r requirements-capabilities.txt") from exc
    uri = os.environ["GRAPHITI_DATABASE_URI"]
    user = os.getenv("GRAPHITI_DATABASE_USER", "neo4j")
    password = os.environ["GRAPHITI_DATABASE_PASSWORD"]
    client = Graphiti(uri, user, password)
    try:
        await client.build_indices_and_constraints()
        result = await client.add_episode(name=name, episode_body=body, source=source,
            source_description="DW capability adapter",
            reference_time=datetime.now(timezone.utc))
        return {"status": "stored", "result": str(result)}
    finally:
        await client.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("name")
    p.add_argument("body")
    p.add_argument("--source", default="dw")
    a = p.parse_args()
    print(json.dumps(asyncio.run(add_episode(a.name, a.body, a.source)), indent=2))


if __name__ == "__main__":
    main()
