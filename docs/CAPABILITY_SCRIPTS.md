# DW Capability Scripts

These are executable adapter scripts, not merely architecture stubs. Optional
providers are imported only when their command is used. The Qwen, networking,
market CSV analysis, mechanical calculations, and policy checks use Python's
standard library.

## Install

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-capabilities.txt
```

Install only the packages needed for the capabilities you enable. Model downloads
and database services are separate setup steps and are not started automatically.

## Commands

### Qwen local inference
Start a local OpenAI-compatible Qwen server first, then:
```bash
export DW_LOCAL_MODEL_URL=http://127.0.0.1:11436/v1/chat/completions
python -m scripts.dw_qwen "Explain the repository architecture"
```

### Speech-to-text / text-to-speech
```bash
python -m scripts.dw_stt recording.wav --model base --language id
python -m scripts.dw_tts "Halo, ini DW." --output output.wav --language a
```
Voice/model files may have separate terms. Verify language and voice licensing.

### Mem0 and Graphiti
```bash
python -m scripts.dw_memory add --user-id local-test --text "DW test preference"
python -m scripts.dw_memory search --user-id local-test --text "test preference"
export GRAPHITI_DATABASE_URI=bolt://127.0.0.1:7687
export GRAPHITI_DATABASE_PASSWORD=...
python -m scripts.dw_graphiti "DW note" "A sample temporal knowledge fact"
```
Use isolated test databases and never put credentials in source control.

### LangGraph checkpoint workflow
```bash
python -m scripts.dw_workflow "inspect test repository" --task-id demo-001
```
This currently demonstrates a durable checkpointed task-planning node. It does
not execute arbitrary code; connect a separately sandboxed executor after review.

### OpenHands coding
Set `DW_SANDBOX_ROOT` to a disposable, non-production workspace. Supply the
argument template matching the exact installed OpenHands CLI version:
```bash
export DW_SANDBOX_ROOT="$HOME/dw-sandboxes"
python -m scripts.dw_openhands --workspace "$HOME/dw-sandboxes/task-1" \
  --task "Add unit tests for the parser" \
  --command-template 'openhands --headless --task {task}'
```
The adapter uses argv without a shell, enforces workspace containment, and applies
a timeout. Verify the CLI's flags with its own help output before use.

### Networking and social APIs
```bash
python -m scripts.dw_network https://your-approved-api.example/health \
  --allow-host your-approved-api.example
export DW_SOCIAL_API_TOKEN=...
python -m scripts.dw_social_api https://your-approved-api.example/v1/profile \
  --allow-host your-approved-api.example
```
Social POST operations require explicit `--confirm-publish` and use official,
authorized APIs only. Do not use this generic adapter for scraping or unsolicited
bulk messaging.

### Market-data analysis
Export historical OHLCV data to CSV with a `close` column:
```bash
python -m scripts.dw_market_analysis prices.csv --window 20
```
Read-only historical analysis only. No exchange credentials, wallet access,
trading automation, or order placement are implemented.

### Mechanical calculations and defensive security
```bash
python -m scripts.dw_mechanical force --mass-kg 12 --acceleration-m-s2 9.81
python -m scripts.dw_mechanical stress --force-n 1000 --area-m2 0.01
python -m scripts.dw_security ./your-authorized-source
```
Mechanical results are educational calculations, not certified engineering
designs. Bandit performs defensive static analysis only.

## Verification

```bash
python -m compileall -q scripts capability_lab tests
python -m unittest discover -s tests -v
```

External integrations need their own acceptance tests against isolated provider
instances. A script existing in the repository does not mean its provider has
been installed, configured, or accepted for production DW.
