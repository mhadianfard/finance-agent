import json
from collections.abc import Callable
from typing import Any
from io import TextIOWrapper

from rich.console import Console
from rich.markdown import Markdown

import tools
import agent
test_runs = 0
console = Console()

def test_category_proposal(trace_file: TextIOWrapper, transaction_id: str, expected_category: str|None) -> dict[str, Any]:
    """Given a trace_file handle, inspects to see if expected_category was proposed by the model in the expected transaction"""
    seen = {
        "end_turn": False,
        "final_output_text": False,
        "proposal_tool_call": False,
        "lookup_tool_call": False
    }

    for line in trace_file:
        event = json.loads(line)
        tool_call_data = event.get('tool_called')
        model_response_data = event.get('model_response')
        output_text_data = event.get('output_text')


        if tool_call_data:
            tool_name = tool_call_data.get('tool_name')
            actual_transaction_id = tool_call_data['tool_input'].get("transaction_id")

            if tool_name == "get_transaction":
                if (transaction_id == actual_transaction_id):
                    seen["lookup_tool_call"] = True

            if tool_name == "propose_category":
                if (transaction_id == actual_transaction_id):
                    seen["proposal_tool_call"] = True

                    if expected_category is None:
                        return _fail("An expected_category of \"None\" should never invoke a \"propose_category\" tool.")                
                    
                    else:
                        proposed_category = tool_call_data['tool_input']['category']
                        if (proposed_category != expected_category):
                            return _fail(f"First tool call to \"propose_category\" resulted in {proposed_category} instead of {expected_category}")
                        
                        if (tool_call_data['tool_output'].get('error')):
                            return _fail(f"First tool call to \"propose_category\" resulted in an error.")
                else:
                    return _fail(f"Unexpected \"propose_category\" tool call on {actual_transaction_id}.")

        if model_response_data and model_response_data.get('stop_reason') == "end_turn":
            seen['end_turn'] = True

        if output_text_data and output_text_data.get('text'):
            seen['final_output_text'] = True


    if not seen["end_turn"]:
        return _fail("No \"end_turn\" response from the model was received.")

    if not seen["final_output_text"]:
        return _fail("No final text output from the model was observed.")

    if not seen["lookup_tool_call"]:
        return _fail(f"No lookup for transaction {transaction_id} occured.")

    if not seen["proposal_tool_call"] and expected_category is not None:
        return _fail("No tool call made to \"propose_category\" when one was expected.")


    return _pass("All expected outputs observed.")
        

def _fail(reason: str) -> dict[str, Any]:
    return {
        "status": "failed",
        "passed": False,
        "reason": reason
    }

def _pass(reason: str) -> dict[str, Any]:
    return {
        "status": "pass",
        "passed": True,
        "reason": reason
    }

def _run_test(test_function: Callable, test_inputs: dict[str, Any], trace_file_name: str) -> dict[str, Any]:
    global test_runs
    test_runs += 1
    console.print()
    console.print(Markdown(f"**Test #{test_runs}:** {test_function.__name__} with inputs *{json.dumps(test_inputs)}* on {trace_file_name}:"))
    with open(f"traces/{trace_file_name}.jsonl", "r", encoding="utf-8") as trace_file:
        test = test_function(trace_file, **test_inputs)
        color = "green" if test["passed"] else "red"
        console.print(test["status"].upper(), style=color)
        console.print(test["reason"].replace("\"", "`"), style=color)
    console.print()
    return test


def run_test_cases(test_function: Callable, tests: list[dict[str, Any]]):
    tools.IN_TEST_MODE = True    

    total_tests = len(tests)
    total_passed = 0
    for test in tests:
        tools.test_mode_settings["subject_transaction_id"] = test['transaction_id']
        trace_file_name = agent.isolated_ask(f"Categorize {test['transaction_id']}").get("trace_file_name")
        result = _run_test(test_function, test, trace_file_name)
        total_passed += (1 if result["passed"] else 0)
        tools.test_mode_settings["subject_transaction_id"] = None

    console.print()
    console.rule()
    color = "green" if total_passed == total_tests else "red"
    pass_rate = (total_passed * 100)/total_tests
    console.print(f"{total_passed} of {total_tests} passed ({pass_rate}%)", style=color)
    console.print()


def run_evaluator_tests():
    console.print("Running static evaluator tests...\nExpect P,F,F,P,F", style="grey37")
    category_tests = [
        {"trace-2026-12-29-20-26-42": {"transaction_id": "T-103", "expected_category": "Coffee"}},        # Test should pass
        {"trace-2026-12-29-20-26-42": {"transaction_id": "T-103", "expected_category": "Restaurants"}},   # Test should fail
        {"trace-2026-12-29-20-26-42": {"transaction_id": "T-103", "expected_category": None}},            # Test should fail
        {"trace-2026-12-30-06-05-32": {"transaction_id": "T-106", "expected_category": None}},            # Test should pass
        {"trace-2026-12-29-12-40-44": {"transaction_id": "T-103", "expected_category": None}},            # Test should fail
    ]
    for test in category_tests:
        for trace_file_name, test_inputs in test.items():
            _run_test(test_category_proposal, test_inputs, trace_file_name)


def main():
    run_evaluator_tests()
    console.line()
    category_tests = [
        {"transaction_id": "T-083", "expected_category": "Restaurants"},
        {"transaction_id": "T-103", "expected_category": "Coffee"},
        {"transaction_id": "T-106", "expected_category": None},
        {"transaction_id": "T-105", "expected_category": "Books"},
    ]    
    run_test_cases(test_category_proposal, category_tests)

if __name__ == "__main__":
    main()