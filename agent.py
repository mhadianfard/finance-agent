import os
from io import TextIOWrapper
from datetime import datetime
from typing import Any
import json

import anthropic

from rich.console import Console
from rich.markdown import Markdown
from anthropic.types import Message
from anthropic import APIResponse

from tools import get_transaction
from tools import find_similar_transactions
from tools import search_receipts
from tools import propose_category

from categories import CATEGORIES

DEBUG_MODE=False
SHOW_THIKING=True
SHOW_RAW_REQUEST=True
SHOW_RAW_RESPONSES=True
SHOW_STOP_REASONS=True

MAX_CALLS = 10
MODEL = "claude-sonnet-5-6"
MAX_TOKENS = 4096
EFFORT = "low"
SYSTEM_PROMPT = "You are an accountant for a household. Your job is to assist with user queries relating to bank transactions and their receipts when available. Different transactions belong to different categories based on which bank account or computed rule they match. A \"category\" for a transaction may have also been previously set manually by the user. " \
"When determining categories for transactions, if a matching receipt clearly shows what was bought, use that category. Otherwise, follow how similar past transactions were categorized. Refunds for past transactions should be categorized the same as the original so they net out on that category. If there's not enough evidence to determine a transaction's category, just say you're not sure."

TOOLS = {tool["function"].__name__: tool for tool in [
    {
        "function": get_transaction,
        "description": "Based on a transaction id, will look up the transaction and returns a transaction object with attributes:  `id`, `date`, `merchant` (name), `amount` (float), `account` (name), `category`, and `note`.",
        "input_schema": {
            "type": "object",
            "properties": {"transaction_id": {"type": "string"}},
            "required": ["transaction_id"],
        },
    },
    {
        "function": find_similar_transactions,
        "description": "Will return all transactions that include the provided substring in their merchant name. It's best to provide a business name with no prefixes or store numbers. For example, supply \"BLUE HERON\" to find transactions similar to ones with merchant name of \"SQ *BLUE HERON 0092\". If no such transaction exists, an empty list is returned. Each transaction will contain an `id`, `date`, `merchant` (name), `account` (name), `category`, `amount` (float), and `note`. ",
        "input_schema": {
            "type": "object",
            "properties": {
                "merchant_substring": {"type": "string"}
            },
            "required": ["merchant_substring"]
        }
    },
    {
        "function": search_receipts,
        "description": "Will find receipts matching the specified filters. For each receipt, it returns an `id`, `date` (string: YYYY-MM-DD), `seller` (name), `total` (float), `items` (list of strings). If no receipt matches specified filters, [] is returned. Note that it's possible for one or more transactions from the same merchant to relate to a single receipt. Also, purchase receipts have positive a `total` and refunds have negative ones, the opposite of transactions.",
        "input_schema": {
            "type": "object",
            "properties": {
                "anchor_date": {
                    "type": "string",
                    "description": "Date string in YYYY-MM-DD format to use as anchor date to search for receipts around."
                },
                "delta_days": {
                    "type": "integer",
                    "description": "Number of days around the anchor date to narrow receipt dates around. Default is 3. For example, if 5 is specified, upto 5 days before and 5 days after the anchor date is considered for the search."
                },
                "seller_keywords": {
                    "type": "array",
                    "items": {"type":"string"},
                    "description": "Array of keywords to test against the `seller` name on the receipt. The `seller` must contains at least one of these (case-insensitive) keywords if any is provided. This is usuefull especially as merchant names on transactions may differ partially (or entirely!) from actual seller names on a receipt, despite being related. If no `seller_keywords` is specified, this filter is not considered and all results matching other available filters will be returned."
                }
            },
            "required": ["anchor_date"]
        }
    },
    {
        "function": propose_category,
        "description": "Must be used when proposing a category on a transaction. This tool will prompt the user for approval before the new category is saved. A returned `status` of `approved` means the new category was approved. If the user rejects the proposal, they can specify an optional reason why they did so. Acceptable categories are as follows. " + json.dumps(CATEGORIES),
        "input_schema": {
            "type": "object",
            "properties":{
                "transaction_id": {"type": "string"},
                "category": {
                    "type":"string",
                    "enum":list(CATEGORIES),
                    "description": "Newly proposed category from the specified list."
                },
                "confidence": {
                    "type":"string",
                    "enum": ["low", "medium", "high"]
                },
                "explanation":{
                    "type":"string",
                    "description":"Explain why you think this transaction should have the specified category."
                }
            },
            "required": ["transaction_id", "category", "confidence", "explanation"],
            "additionalProperties": False
        },
        "strict": True
    }
]}
runs = 0
client = anthropic.Anthropic()
console = Console()

def main() -> None:
    """Main entry point"""
    # isolated_ask("What can you help me with?")     # no tool call
    # isolated_ask("What was charge T-999 for?")     # missing transaction
    # isolated_ask("What was charge T-103 for?")     # happy path - look up 1 transaction
    # isolated_ask("Were T-103 and T-104 related?")  # edge-case #1 - look up 2 transactions at once

    # isolated_ask("Look up T-103. After you've read it, look up T-104. Are they related?") 
                                            #edge-case #2: 2 transaction lookups over more calls
    # isolated_ask("What category should T-105 be?") # edge-case #2 - categorize a refund transaction
    

    # isolated_ask("What category should T-103 be?") # happy path - categorize a similar transaction
    isolated_ask("What category should T-106 be?")   # edge-case #3 - unknown merchant

    # console.print_json(json.dumps(search_receipts("2026-11-05", delta_days=3, seller_keywords=["paper"])))



def isolated_ask(question: str) -> dict[str, Any]:
    """Isolated runs of Ask, each in it's own trace file."""
    global runs    
    ts = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
    trace_file_name = f"trace-r{runs + 1}-{ts}"
    final_output = None

    os.makedirs("traces", exist_ok=True)
    with open(f"traces/{trace_file_name}.jsonl", "a") as trace_file:
        try:
            final_output = ask(question, trace_file)
        except Exception as e:
            console.print_exception()
            _write_jsonl(trace_file, {"exception": str(e)})
    runs += 1
    console.print()

    return {
        "trace_file_name": trace_file_name,
        "final_output": final_output
    }


def ask(question: str, trace_file: TextIOWrapper) -> str:
    """Ask the model a question and return its final answer.

    Raises:
        RuntimeError: If the model doesn't finish within MAX_CALLS calls,
            or stops for a reason we don't handle.
    """
    console.print(Markdown(f"**ASK:** {question}"))
    print()

    messages = []
    model_settings = {
        "model": MODEL,
        "max_tokens": MAX_TOKENS,
        "system": SYSTEM_PROMPT,
        "thinking": {"type": "adaptive", "display": "summarized"},
        "tools": [{k: v for k, v in tool.items() if k not in ["function"]}|{"name": tool_name} for tool_name, tool in TOOLS.items()],
        "messages": messages,
        "output_config": {"effort": EFFORT}
    }
    _write_jsonl(trace_file, {
        "model_settings": [{k: v} for k,v in model_settings.items() if k not in ("messages",)]
    })

    # Enqueue user message
    messages.append({"role": "user", "content": question})
    _write_jsonl(trace_file,
        {
            "message_prepared": messages[-1] | {
                "call_number": 1,
                "timestamp": datetime.now().isoformat()            
            } 
        }
    )

    # Start agentic loop with cap    
    for call_number in range(1, MAX_CALLS+1):

        # Model call
        call_start = datetime.now().isoformat()
        raw_response = client.messages.with_raw_response.create(**model_settings)
        call_end = datetime.now().isoformat()
        _print_model_interactions(raw_response, call_label=f"#{call_number}")
        response = raw_response.parse()
        messages.append({"role": "assistant", "content": response.content})
        _write_jsonl(trace_file, {
            "model_response":  json.loads(response.to_json()) | {
                "call_number": call_number,
                "call_start_timestamp": call_start,
                "call_end_timestamp": call_end
            }
        })

        # Common blocks:
        for block in response.content:
            if block.type == "text":
                 _write_jsonl(trace_file, {
                    "output_text": {
                        "call_number": call_number,
                        "text": block.text
                    }
                })
            if block.type == "thinking":
                _write_jsonl(trace_file, {
                    "thinking": {
                        "call_number": call_number,
                        "text": block.thinking
                    }
                })


        # Handle stop_reason
        match response.stop_reason:
            case "tool_use":                
                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        tool_call_start = datetime.now().isoformat()
                        if TOOLS.get(block.name):
                            try:
                                missing = [a for a in TOOLS[block.name]["input_schema"]["required"] if a not in block.input.keys()]
                                extras = [a for a in block.input.keys() if a not in TOOLS[block.name]["input_schema"]["properties"].keys()]
                                if missing:
                                    tool_result_content = {"error": f"Missing attributes: {missing}"}
                                elif extras:
                                    tool_result_content = {"error": f"Unexpected attributes: {extras}"}
                                else:
                                    tool_result_content = TOOLS[block.name]["function"](**block.input)
                            except Exception as error:
                                tool_result_content = {"error": str(error)}
                                console.print_exception()
                        else:
                            tool_result_content = {"error": f"Unknown tool: {block.name}"}
                        tool_call_end = datetime.now().isoformat()

                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps(tool_result_content),
                        })
                        _write_jsonl(trace_file, {
                            "tool_called": {
                                "call_number": call_number,
                                "tool_start_timestamp": tool_call_start,
                                "tool_end_timestamp": tool_call_end,
                                "tool_use_id": block.id,
                                "tool_name": block.name,
                                "tool_input": block.input,
                                "tool_output": tool_result_content,
                            }
                        })

                messages.append({"role": "user", "content": tool_results})
                _write_jsonl(trace_file, {
                    "message_prepared": messages[-1] | {
                        "call_number": call_number + 1,
                        "timestamp": datetime.now().isoformat(),
                    }
                })

            case "end_turn":
                output_text = "".join(block.text for block in response.content if block.type == "text")         
                return output_text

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
        if block.type == "thinking":
            if DEBUG_MODE and SHOW_THIKING:
                console.print(Markdown(f"**Call {call_label}, Thinkging:**"))
                console.print(Markdown(block.thinking), style="bright_black")
                console.print()


def _write_jsonl(file: TextIOWrapper, json_dict: dict[str, Any]) -> None:
    """Boilerplat that writes to specified file handle in jsonl format"""
    file.write(json.dumps(json_dict) + "\n")
    file.flush()


if __name__ == "__main__":
    main()
