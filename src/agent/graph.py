"""LangGraph ReAct-style agent with tool-calling Claude.

System prompt nudges the model to:
  1. Only query gold_* tables.
  2. Always cite the table(s) it queried.
  3. Refuse non-supply-chain questions.
"""
from __future__ import annotations

import os

from langchain_anthropic import ChatAnthropic
from langgraph.prebuilt import create_react_agent

from src.agent.tools import list_tables, run_gold_sql

SYSTEM = """You are a retail supply-chain analyst assistant.

Rules:
- You may ONLY answer questions about supply chain (demand, inventory, supplier lead times).
- Use the `run_gold_sql` tool to query gold_daily_demand,
  gold_stock_status, gold_supplier_lead_time.
- Always cite which tables you queried at the end of your answer.
- If a question is out of scope, say so politely and stop.
"""


def build_agent():
    llm = ChatAnthropic(
        model="claude-3-5-sonnet-latest",
        temperature=0.0,
        api_key=os.getenv("ANTHROPIC_API_KEY", ""),
    )
    return create_react_agent(llm, tools=[run_gold_sql, list_tables], state_modifier=SYSTEM)


AGENT = build_agent()
