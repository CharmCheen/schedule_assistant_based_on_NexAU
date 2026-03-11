from __future__ import annotations

from pathlib import Path
import sys

from schedule_assistant.agent import build_agent, build_runtime_context

EXIT_COMMANDS = {"exit", "quit", "q"}


def _safe_print(text: str) -> None:
    try:
        print(text)
    except UnicodeEncodeError:
        encoding = sys.stdout.encoding or "utf-8"
        safe_text = text.encode(encoding, errors="replace").decode(encoding, errors="replace")
        print(safe_text)


def main() -> int:
    project_dir = Path(__file__).resolve().parents[1]

    try:
        agent = build_agent(project_dir)
    except RuntimeError as exc:
        print(f"Configuration error: {exc}")
        return 1

    print("schedule_assistant is ready.")
    print("Enter a request, or type exit to quit.")

    while True:
        try:
            user_input = input("\nYou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            return 0

        if not user_input:
            continue

        if user_input.lower() in EXIT_COMMANDS:
            print("Bye.")
            return 0

        response = agent.run(
            message=user_input,
            context=build_runtime_context(),
        )
        _safe_print(f"\nAssistant> {response}")


if __name__ == "__main__":
    raise SystemExit(main())
