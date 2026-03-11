from __future__ import annotations

from datetime import datetime
from pathlib import Path

from nexau import Agent
from nexau.archs.main_sub.config import AgentConfig

from schedule_assistant.settings import ensure_required_env_vars, load_project_env


def build_agent(project_dir: Path) -> Agent:
    load_project_env(project_dir)
    ensure_required_env_vars()

    config_path = project_dir / "configs" / "agent.yaml"
    config = AgentConfig.from_yaml(config_path)

    if config.llm_config and config.llm_config.api_type == "anthropic_chat_completion":
        config.tool_call_mode = "anthropic"
    else:
        config.tool_call_mode = "openai"

    return Agent(config=config)


def build_runtime_context() -> dict[str, str]:
    return {
        "current_time": datetime.now().isoformat(timespec="seconds"),
        "project_name": "schedule_assistant",
        "project_stage": "initialization",
    }
