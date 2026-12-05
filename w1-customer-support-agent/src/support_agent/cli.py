"""Chat with Pine in the terminal (PROVIDED).

  python -m support_agent.cli          # Agent SDK (M3b onwards)
  python -m support_agent.cli --raw    # your raw Messages API loop (M3a)

Commands: /facts shows the case-facts block, /reset starts a new case, /quit exits.
"""
from __future__ import annotations

import argparse
import asyncio

from . import state
from .config import ConfigError, load_config
from .prompts import build_case_facts

DIM, RESET = "\033[2m", "\033[0m"


def _show(result) -> None:
    if result.tool_calls:
        print(f"{DIM}  tools: {' → '.join(result.tool_calls)}{RESET}")
    print(f"Pine: {result.reply}\n")


def raw_chat() -> None:
    from .loop_raw import run_conversation
    history: list = []
    while True:
        text = input("You: ").strip()
        if text in ("/quit", "/exit"):
            return
        if text == "/reset":
            state.reset(); history = []; print("(new case)\n"); continue
        if text == "/facts":
            print(build_case_facts(state.current()), "\n"); continue
        result = run_conversation(text, history=history)
        history = result.messages
        _show(result)


async def sdk_chat() -> None:
    from claude_agent_sdk import ClaudeSDKClient
    from .agent import ask, build_options
    while True:
        state.reset()
        async with ClaudeSDKClient(options=build_options()) as client:
            while True:
                text = input("You: ").strip()
                if text in ("/quit", "/exit"):
                    return
                if text == "/reset":
                    print("(new case)\n"); break
                if text == "/facts":
                    print(build_case_facts(state.current()), "\n"); continue
                _show(await ask(client, text))


def main() -> None:
    parser = argparse.ArgumentParser(description="Chat with the Harbor & Pine support agent")
    parser.add_argument("--raw", action="store_true", help="use the raw Messages API loop")
    args = parser.parse_args()
    try:
        print(f"{DIM}{load_config().describe()}{RESET}")
    except ConfigError as e:
        raise SystemExit(f"Config problem: {e}")
    state.reset()
    print("Harbor & Pine support. Try: 'I'm omar.haddad@example.com, order 1042. Where is it?'\n")
    raw_chat() if args.raw else asyncio.run(sdk_chat())


if __name__ == "__main__":
    main()
