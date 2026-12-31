"""Run Qwen through a local OpenAI-compatible inference endpoint (stdlib only)."""
import argparse, json, os, urllib.request, urllib.error


def chat(prompt: str, base_url: str | None = None, model: str | None = None,
         timeout: int = 120, max_tokens: int = 700) -> dict:
    base = (base_url or os.getenv("DW_LOCAL_MODEL_URL", "http://127.0.0.1:11436/v1/chat/completions")).strip()
    model_name = model or os.getenv("DW_LOCAL_MODEL_NAME", "qwen-local")
    payload = {"model": model_name, "messages": [{"role": "user", "content": prompt}],
               "temperature": 0.2, "max_tokens": max_tokens, "stream": False}
    req = urllib.request.Request(base, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            data = json.loads(response.read().decode())
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Local inference request failed: {exc}") from exc
    choices = data.get("choices") or []
    if not choices:
        raise RuntimeError(f"Provider returned no choices: {data}")
    return {"model": data.get("model", model_name),
            "text": choices[0].get("message", {}).get("content", ""),
            "usage": data.get("usage", {})}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt")
    parser.add_argument("--url")
    parser.add_argument("--model")
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()
    print(json.dumps(chat(args.prompt, args.url, args.model, args.timeout), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
