import json
import anthropic
from rich.console import Console
from rich.markdown import Markdown
from typing import Any
from transactions import TRANSACTIONS
from anthropic.types import Message

SHOW_RAW_RESPONSES=True
SHOW_STOP_REASONS=True

MAX_CALLS = 10
MODEL = "claude-sonnet-5-6"
MAX_TOKENS = 4096
EFFORT = "low"
TOOLS = [
    {
        "name": "get_transaction",
        "description": "Based on a transaction id, will look up the transaction and returns a transaction object with attributes:  `date`, `merchant` (name), `amount`, `account` (name), `category`, and `note`",
        "input_schema": {
            "type": "object",
            "properties": {"transaction_id": {"type": "string"}},
            "required": ["transaction_id"],
        },
    }
]
client = anthropic.Anthropic()
console = Console()


def main() -> None:
    # ask("What can you help me with?")     # no tool call
    # ask("What was charge T-999 for?")     # missing transaction
    # ask("What was charge T-103 for?")     # happy path (1 transaction)
    # ask("Were T-103 and T-104 related?")    # edge-case #1: 2 transaction lookups
    ask("Look up T-103. After you've read it, look up T-104. Are they related?") #edge-case #2: 2 transaction lookups over more calls


def ask(question: str) -> str:
    """Ask the model a question and return its final answer.

    Raises:
        RuntimeError: If the model doesn't finish within MAX_CALLS calls,
            or stops for a reason we don't handle.
    """
    messages = []
    messages.append({"role": "user", "content": question})

    for call_number in range(1, MAX_CALLS+1):
        
        # Model call
        response = client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            tools=TOOLS,
            messages=messages,
            output_config={"effort": EFFORT}
        )
        
        _print_model_response(response, call_label=f"#{call_number}")
        messages.append({"role": "assistant", "content": response.content})

        # Handle stop_reason
        match response.stop_reason:
            case "tool_use":
                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        match block.name:
                            case "get_transaction":
                                tool_result_content = get_transaction(block.input.get("transaction_id"))
                            case _:
                                tool_result_content = {
                                    "error": f"Unknown tool: {block.name}"
                                }
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps(tool_result_content),
                        })

                messages.append({"role": "user", "content": tool_results})

            case "end_turn":
                return "".join(block.text for block in response.content if (block.type == "text"))

            case _:
                raise RuntimeError(f"Unimplemented stop_reason: {response.stop_reason}")
            
    raise RuntimeError(f"Unable to complete the agentic turn in {MAX_CALLS} calls.")


def _print_model_response(response: Message, call_label: str = "") -> None:
    """a standard printing of a model's response to Console"""
    if SHOW_RAW_RESPONSES:
        console.print(Markdown(f"**Call {call_label}, Raw Response:**"))
        console.print_json(response.to_json())

    if SHOW_STOP_REASONS:
        console.print(Markdown(f"**Call {call_label}, Stop Reason:**"))
        console.print(f"\t{response.stop_reason}\n")
    
    for block in response.content:
        if block.type == "text":
            console.print(Markdown(f"**Call {call_label}, Text Response:**"))
            console.print(Markdown(block.text))


def get_transaction(transaction_id: str) -> dict[str, Any]:
    """get a transaction by its id"""
    transaction = TRANSACTIONS.get(transaction_id)
    if transaction is None:
        return {"error": f"No transaction with ID {transaction_id}"}
    return transaction


if __name__ == "__main__":
    main()
