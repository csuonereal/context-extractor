# Context Extractor

Use powerful cloud AI assistants (ChatGPT, Claude, Gemini, ...) **without sending them your private data**.

A local model finds private details (names, emails, phone numbers, addresses, companies, IBANs) in your prompt and replaces them with placeholders. You send only the redacted prompt to the cloud AI, then restore the real values in its answer, locally.

```
My name is Daniel, mail daniel@example.com  →  My name is {name_1}, mail {email_1}
```

Everything except the redacted prompt stays on your machine. Detection runs with [Ollama](https://ollama.com).

## Workflow

```mermaid
flowchart LR
    subgraph local[Your machine]
        A[Prompt with<br/>private data] -->|Extract| B[Redacted prompt<br/>+ mapping]
        B -->|Improve, optional| C[Clearer<br/>redacted prompt]
        E[Answer with<br/>placeholders] -->|Restore| F[Answer with<br/>real values]
    end
    C -->|copy| D[Cloud AI<br/>ChatGPT etc.]
    D -->|copy| E
```

The **mapping** (`{name_1}` → `Daniel`) never leaves your machine. It lives only in the browser session.

## How it works

```mermaid
flowchart LR
    A[Streamlit UI] -->|POST /extract| B[FastAPI]
    B --> C[Regex rules<br/>email, IBAN, phone]
    B --> D[Ollama LLM<br/>names, addresses, companies]
    C --> E[Redactor]
    D --> E
    E -->|redacted text + mapping| A
    A -->|POST /improve| F[Ollama LLM<br/>rewrite prompt]
    F --> G[Placeholder check]
    G --> A
    A -->|POST /restore| H[Restore<br/>placeholders → values]
    H --> A
```

1. **Regex** finds things with a fixed shape (emails, IBANs, phone numbers): fast and reliable.
2. **LLM** finds things without a fixed shape (names, addresses, companies), returned as structured JSON. Implausible results are filtered out in code.
3. **Redactor** replaces every value with a placeholder (`{name_1}`, `{email_1}`, ...) in a single pass, longest values first. The same value always gets the same placeholder.
4. **Improve** (optional) rewrites the redacted prompt. The backend verifies that no placeholder was lost or invented.
5. **Restore** swaps the placeholders in the AI's answer back to the real values. Don't paste the restored text back into the cloud AI.

## Requirements

- Python 3.10+
- [Ollama](https://ollama.com) running locally
- A model, default `qwen3.5:9b`:
  ```bash
  ollama pull qwen3.5:9b
  ```

## Setup

```bash
python -m venv venv
source venv/bin/activate        # fish: source venv/bin/activate.fish
pip install -r requirements.txt
```

## Run

Two terminals, from the project root:

```bash
uvicorn backend.main:app --reload    # backend  → http://localhost:8000/docs
streamlit run frontend/app.py        # frontend → http://localhost:8501
```

Use a different model:

```bash
OLLAMA_MODEL=llama3.1 uvicorn backend.main:app --reload
```

## API

| Endpoint        | Request         | Response                                                           |
| --------------- | --------------- | ------------------------------------------------------------------ |
| `POST /extract` | `{"text": str}` | `{"redacted_text": str, "mapping": {placeholder: value}}`          |
| `POST /improve` | `{"text": str}` | `{"improved_text": str}`, or `502` if the model broke placeholders |
| `POST /restore` | `{"text": str, "mapping": {placeholder: value}}` | `{"restored_text": str}`                                 |

## Tests

```bash
python -m pytest -v
```

Unit tests cover the redactor, restore, regex rules, entity filter and placeholder check. They don't call the LLM.

## Evaluation

`eval/cases.csv` contains test prompts with the values that **must be redacted** and the values that **must be kept**. To run all of them through the real model:

```bash
python -m eval.run_eval
```

Results are written to `eval/results/<date>_<model>.csv`, and a summary is printed:
leaks, over-redaction, placeholder errors, average time per stage.
Run it after every prompt or model change and compare with the previous run.

## Project structure

```
backend/
  main.py              FastAPI app: /extract, /improve, /restore
  schemas.py           Pydantic models (requests, responses, LLM output schema)
  extractor/
    regex_rules.py     email, IBAN and phone patterns
    llm.py             Ollama calls: extraction, entity filter, prompt improvement, placeholder check
    redactor.py        redact (values → placeholders) and restore (placeholders → values)
frontend/
  app.py               Streamlit UI
tests/                 pytest unit tests
eval/
  cases.csv            evaluation inputs + expectations
  run_eval.py          runs the evaluation
```
