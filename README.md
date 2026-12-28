# Finance agent

A command-line AI agent that works out what an unexplained household transaction was for. It gathers evidence, proposes a category, and records nothing until a person decides.

It is a personal project, still in progress. I'm building it to learn how agents work underneath, so the agent loop is written by hand in Python on the [Claude API](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works), without an agent framework.

**All the transactions and receipts in this repo are invented.**

## Example

Transaction T-103 is a $54.00 card charge from `SQ *BLUE HERON 0092`. Asked "What category should T-103 be?", the agent looks up the charge, searches past transactions and receipts, then proposes a category. In one run, after I approved the proposal, it answered:

> T-103 ($54.00 at Blue Heron on Nov 5) is Coffee. [...]
>
> Receipt R-03 from Blue Heron Cafe, dated Nov 4, matches the amount. It shows two 1 kg bags of coffee beans and a pour-over filter pack.
>
> Some earlier, larger Blue Heron charges (T-083 and T-086) are categorized as Restaurants. I went with the receipt because it shows what was actually bought this time.

A rule based on the merchant name can't settle this one, because the same cafe appears under both Coffee and Restaurants. When there is no receipt and no history, as with T-106, the agent is told to say it isn't sure.

## How it works

```mermaid
flowchart TD
    Q[Question] --> M[Call the model]
    M -->|asks for tools| T[Run the tools]
    T -->|results| M
    M -->|finished| A[Final answer]
    T -.->|propose_category| H{Person approves?}
    H -.->|yes, or no with a reason| T
```

- **The loop** is `ask()` in `agent.py`. It sends the conversation to the model, runs any tools the model asks for, adds the results and calls the model again.
- **It stops** when the model finishes its answer. If that takes more than 10 calls, it raises an error, so a confused run can't go on forever.
- **Tool errors go back to the model** as results, so it can correct itself.

| Tool | What it does |
| --- | --- |
| `get_transaction` | Looks up one transaction by ID |
| `find_similar_transactions` | Finds transactions whose merchant name contains some text |
| `search_receipts` | Finds receipts near a date, optionally filtered by seller |
| `propose_category` | Shows a proposal with a confidence level and a reason, then waits for approval |

The model can only propose. Approval is a prompt in the terminal, inside the tool's own code, and pressing Enter without an answer means no. Approvals and rejections are both appended to `decisions.jsonl`. The transactions themselves are never changed.

## Run it

You need Python 3.10 or newer and a [Claude API key](https://platform.claude.com/). Each run makes a few paid API calls.

```bash
git clone https://github.com/mhadianfard/finance-agent.git
cd finance-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key"
python agent.py
```

To ask something else, edit the question in `main()` in `agent.py`. Other examples are there, commented out. Full requests and responses are printed so each step is visible; set `DEBUG_MODE = False` for just the answers.

## Files

| File | Contents |
| --- | --- |
| `agent.py` | The loop, system prompt and tool descriptions |
| `tools.py` | The four tools |
| `categories.py` | The allowed categories |
| `transactions.py`, `receipts.py` | Invented data |

## Not built yet

- **Tests that score the agent.** I have only checked it by hand on a few cases, so I can't say how accurate it is.
- **Protection against hidden instructions** in receipts and merchant names.
- **Memory.** Decisions are saved but not read back, so a correction doesn't carry over to the next run.

Those come next, in roughly that order. After that I plan to add document search, an MCP server and a cloud deployment.
