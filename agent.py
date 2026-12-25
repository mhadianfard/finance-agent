import json
import anthropic
from rich.console import Console
from rich.markdown import Markdown
from typing import Any
from transactions import TRANSACTIONS
from anthropic.types import Message

MODEL = "claude-sonnet-5-6"
MAX_TOKENS = 4096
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
    ask("What can you help me with?")
    # ask("What was charge T-999 for?")  # missing transaction


def ask(question: str) -> str:
    """ask the model a question"""
    messages = []
    messages.append({"role": "user", "content": question})

    # Initial model call
    response = _call_model(messages)
    _print_model_response(response, call_label="#1")
    messages.append({"role": "assistant", "content": response.content})
    # Handel initial stop_reason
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

            # Tool response call
            response = _call_model(messages)
            _print_model_response(response, call_label="#2")
            messages.append({"role": "assistant", "content": response.content})

        case "end_turn":
            # premature end     
            pass

        case _:
            raise RuntimeError(f"Unimplemented stop_reason: {response.stop_reason}")

    return "".join(block.text for block in response.content if (block.type == "text"))


def _call_model(messages: list[dict[str, Any]], effort: str = "low") -> Message:
    """call the model with standard parameters"""
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        tools=TOOLS,
        messages=messages,
        output_config={"effort": effort}        
    )
    return response


def _print_model_response(response: Message, call_label: str = "") -> None:
    """a standard printing of a model's response to Console"""
    console.print(Markdown(f"**Call {call_label}, Raw Response:**"))
    console.print_json(response.to_json())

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
