#!/bin/bash
cd "$(dirname "$0")"
latest=$(ls -t traces/*.jsonl | head -1)

.venv/bin/python - "$latest" <<'PY' | less -R
import sys
from rich.console import Console

console = Console(force_terminal=True)
console.print(f"[bold]{sys.argv[1]}[/bold]")
with open(sys.argv[1]) as trace:
    for line in trace:
        console.print_json(line)
        console.rule()
PY