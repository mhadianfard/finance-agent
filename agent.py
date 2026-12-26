import json
import anthropic

from rich.console import Console
from rich.markdown import Markdown
from anthropic.types import Message
from anthropic import APIResponse

from tools import get_transaction
from tools import find_similar_transactions

DEBUG_MODE=True
SHOW_RAW_REQUEST=True
SHOW_RAW_RESPONSES=True
SHOW_STOP_REASONS=True

MAX_CALLS = 10
MODEL = "claude-sonnet-5-6"
MAX_TOKENS = 4096
EFFORT = "low"
TOOLS = {tool["function"].__name__: tool for tool in [
    {
        "function": get_transaction,
        "description": "Based on a transaction id, will look up the transaction and returns a transaction object with attributes:  `id`, `date`, `merchant` (name), `amount`, `account` (name), `category`, and `note`.",
        "input_schema": {
            "type": "object",
            "properties": {"transaction_id": {"type": "string"}},
            "required": ["transaction_id"],
        },
    },
    {
        "function": find_similar_transactions,
        "description": "Will return all transactions that include the provided substring in their merchant name. It's best to provide a business name with no prefixes or store numbers. For example, supply \"BLUE HERON\" to find transactions similar to ones with merchant name of \"SQ *BLUE HERON 0092\". If no such transaction exists, an empty list is returned. Each transaction will contain an `id`, `date`, `merchant` (name), `account` (name), `category`, `amount`, and `note`. ",
        "input_schema": {
            "type": "object",
            "properties": {
                "merchant_substring": {"type": "string"}
            },
            "required": ["merchant_substring"]
        }
    }
]}
client = anthropic.Anthropic()
console = Console()


def main() -> None:
    # ask("What can you help me with?")     # no tool call
    # ask("What was charge T-999 for?")     # missing transaction
    # ask("What was charge T-103 for?")     # happy path - look up 1 transaction
    # ask("Were T-103 and T-104 related?")  # edge-case #1 - look up 2 transactions at once

    # ask("Look up T-103. After you've read it, look up T-104. Are they related?") 
                                            #edge-case #2: 2 transaction lookups over more calls
    
    ask("What category should T-103 be?")   # happy path - categorize a similar transaction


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
        raw_response = client.messages.with_raw_response.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            tools=[{k: v for k, v in tool.items() if k not in ["function"]}|{"name": tool_name} for tool_name, tool in TOOLS.items()],
            messages=messages,
            output_config={"effort": EFFORT}
        )        
        _print_model_interactions(raw_response, call_label=f"#{call_number}")
        response = raw_response.parse()
        messages.append({"role": "assistant", "content": response.content})

        # Handle stop_reason
        match response.stop_reason:
            case "tool_use":
                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        if TOOLS.get(block.name):
                            missing = [a for a in TOOLS[block.name]["input_schema"]["required"] if a not in block.input.keys()]
                            extras = [a for a in block.input.keys() if a not in TOOLS[block.name]["input_schema"]["properties"].keys()]
                            if missing:
                                tool_result_content = {"error": f"Missing attributes: {missing}"}
                            elif extras:
                                tool_result_content = {"error": f"Unexpected attributes: {extras}"}
                            else:
                                tool_result_content = TOOLS[block.name]["function"](**block.input)
                        else:
                            tool_result_content = {"error": f"Unknown tool: {block.name}"}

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


def _print_model_interactions(raw_response: APIResponse[Message], call_label: str = "") -> None:
    """a standard printing of a model's response to Console"""
    if DEBUG_MODE and SHOW_RAW_REQUEST:
        console.print(Markdown(f"**Call {call_label}, Raw Request:**"))
        console.print_json(raw_response.http_request.content.decode())
        console.print()

    response = raw_response.parse()
    if DEBUG_MODE and SHOW_RAW_RESPONSES:
        console.print(Markdown(f"**Call {call_label}, Raw Response:**"))
        console.print_json(response.to_json())
        console.print()

    if DEBUG_MODE and SHOW_STOP_REASONS:
        console.print(Markdown(f"**Call {call_label}, Stop Reason:**"))
        console.print(f"\t{response.stop_reason}\n")
        console.print()
    
    for block in response.content:
        if block.type == "text":
            if DEBUG_MODE:
                console.print(Markdown(f"**Call {call_label}, Text Response:**"))
            console.print(Markdown(block.text))
            console.print()


if __name__ == "__main__":
    main()
