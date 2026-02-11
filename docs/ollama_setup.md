# Ollama Setup for LLM Rephrasing

The diagnostic agent can optionally use a local LLM (DeepSeek-R1-1.5B via Ollama) to rephrase template responses into more natural language. This is entirely optional — the agent works without it.

## Install Ollama

```bash
# macOS
brew install ollama

# Or download from https://ollama.com
```

## Start Ollama and pull the model

```bash
ollama serve          # start the server (runs on localhost:11434)
ollama pull deepseek-r1:1.5b   # ~1 GB download
```

## Verify

```bash
curl http://localhost:11434/api/tags   # should return JSON with model list
```

## Run the agent

```bash
# With LLM rephrasing (auto-detects Ollama)
python src/interactive.py

# Without LLM rephrasing
python src/interactive.py --no-llm
```

If Ollama is not running, the agent falls back to template responses automatically.

## Model Recommendations

The default model (`deepseek-r1:1.5b`) is the smallest and fastest but struggles with instruction following — it may hallucinate terms, expose its meta-task, or generate verbose output. The code includes output guardrails to catch these issues, but a larger model produces cleaner results.

Recommended alternatives:

| Model | Size | Quality | Command |
|-------|------|---------|---------|
| `deepseek-r1:1.5b` | ~1 GB | Usable with guardrails | `ollama pull deepseek-r1:1.5b` |
| `qwen2.5:3b` | ~2 GB | Good instruction following | `ollama pull qwen2.5:3b` |
| `deepseek-r1:7b` | ~4 GB | Best quality | `ollama pull deepseek-r1:7b` |

To use a different model, pass it to the `LLMRephraser` constructor:

```python
from llm_rephraser import LLMRephraser
rephraser = LLMRephraser(model="deepseek-r1:7b")
```
