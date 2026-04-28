"""Tiny CLI: `python -m src.agent.cli "Which SKUs are at risk of stockout?"`."""
from __future__ import annotations

import sys

from src.agent.graph import AGENT


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python -m src.agent.cli '<question>'")
        raise SystemExit(2)
    question = " ".join(sys.argv[1:])
    result = AGENT.invoke({"messages": [("user", question)]})
    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()
