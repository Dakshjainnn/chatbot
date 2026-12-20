# EVA — Rule-Based Banking Chatbot

A conversational assistant for banking support queries, built on pattern matching and a structured knowledge base rather than an LLM. Handles multi-step identity verification before releasing account information.

## Features

- **Intent matching** — regex-driven pattern matching over a configurable knowledge base
- **Multi-step verification** — prompts for the last 4 digits of the account, then date of birth, before answering account-specific questions
- **Conversation context** — tracks what it is currently expecting (`expecting_last4`, `expecting_dob`) so follow-up replies are interpreted correctly
- **Account lookup** — reads customer records from a CSV backing store
- **Logging** — timestamped logs of initialisation, data loading and query handling

## How it works

`Chatbot` is configured at construction time:

```python
bot = Chatbot(
    name="EVA",
    knowledge_base=None,   # falls back to the built-in default
    use_regex=True,
    csv_file="fake_accounts.csv",
)
```

Setting `use_regex=False` switches to simple keyword matching, which makes it easy to compare the two strategies.

## Getting started

```bash
pip install pandas
python main.py
```

## Project layout

| Path | Description |
|---|---|
| `main.py` | `Chatbot` class and conversation loop |
| `fake_accounts.csv` | Synthetic account records used for lookup |
| `Chatbot_Explanation_and_Analysis.docx` | Write-up of the design and analysis |

## Note

All account data is synthetic and generated for testing — no real customer information is present.
