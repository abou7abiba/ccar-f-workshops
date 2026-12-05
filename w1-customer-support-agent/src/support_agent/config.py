"""Model endpoint configuration (PROVIDED). Everything that calls a Claude model reads it from here.

Settings come from environment variables, usually from the workshop's .env file (gitignored).
Two options:

  anthropic   Anthropic's API at its default base URL. Needs ANTHROPIC_API_KEY.
  custom      Your own endpoint that speaks the Anthropic Messages API and serves Claude models,
              e.g. an LLM gateway. Needs ANTHROPIC_BASE_URL and ONE credential:
                ANTHROPIC_API_KEY    → sent as the x-api-key header
                ANTHROPIC_AUTH_TOKEN → sent as Authorization: Bearer

LLM_PROVIDER picks the option. If it isn't set, "custom" is used when ANTHROPIC_BASE_URL is set,
otherwise "anthropic".

Optional: CLAUDE_MODEL (the model name the endpoint serves), CLAUDE_EVAL_MODEL (cheaper model for CI),
ANTHROPIC_CUSTOM_HEADERS ("Name: Value" per line), CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1.

The variable names are the ones Claude Code itself reads, so the same .env values also route your own
Claude Code sessions and the CI review through the same endpoint.

Check your settings:   uv run python -m support_agent.config              (show them, secret masked)
                       uv run python -m support_agent.config --ping       (1-token request, raw API)
                       uv run python -m support_agent.config --ping-sdk   (1-turn request via the Agent SDK)
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

DEFAULT_BASE_URL = "https://api.anthropic.com"
DEFAULT_MODEL = "claude-sonnet-5-5"
DEFAULT_EVAL_MODEL = "claude-haiku-5-5"
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class ConfigError(Exception):
    """The .env settings are missing or inconsistent. The message says what to fix."""


@dataclass(frozen=True)
class ModelConfig:
    provider: str
    base_url: str
    api_key: str | None
    auth_token: str | None
    model: str
    eval_model: str
    custom_headers: dict[str, str]
    disable_betas: bool

    @property
    def credential_kind(self) -> str:
        return "Authorization: Bearer (ANTHROPIC_AUTH_TOKEN)" if self.auth_token else "x-api-key (ANTHROPIC_API_KEY)"

    def describe(self) -> str:
        """A one-line summary that is safe to print: the secret is masked."""
        secret = self.auth_token or self.api_key or ""
        masked = f"{secret[:4]}…{secret[-4:]}" if len(secret) > 12 else "set"
        return (f"provider={self.provider} · base_url={self.base_url} · credential={self.credential_kind} "
                f"[{masked}] · model={self.model}")


def _parse_headers(raw: str) -> dict[str, str]:
    headers = {}
    for line in raw.replace("\\n", "\n").splitlines():
        if ":" in line:
            name, value = line.split(":", 1)
            headers[name.strip()] = value.strip()
    return headers


def load_config(env: Mapping[str, str] | None = None, *, read_env_file: bool = True) -> ModelConfig:
    """Read and validate the settings. Raises ConfigError with a fix-it message."""
    if env is None:
        if read_env_file and ENV_FILE.exists():
            from dotenv import load_dotenv
            load_dotenv(ENV_FILE, override=False)   # real environment variables win over .env
        env = os.environ

    def get(name: str) -> str | None:
        value = (env.get(name) or "").strip()
        return value or None

    api_key, auth_token, base_url = get("ANTHROPIC_API_KEY"), get("ANTHROPIC_AUTH_TOKEN"), get("ANTHROPIC_BASE_URL")
    provider = (get("LLM_PROVIDER") or ("custom" if base_url else "anthropic")).lower()

    if provider == "anthropic":
        if not (api_key or auth_token):
            raise ConfigError("LLM_PROVIDER=anthropic needs ANTHROPIC_API_KEY in .env "
                              "(create one at https://platform.claude.com).")
        if base_url and base_url.rstrip("/") != DEFAULT_BASE_URL:
            raise ConfigError("ANTHROPIC_BASE_URL is set but LLM_PROVIDER=anthropic. Set LLM_PROVIDER=custom to use "
                              "your endpoint, or clear ANTHROPIC_BASE_URL to use Anthropic's API.")
        base_url = DEFAULT_BASE_URL   # explicit, so a stray ANTHROPIC_BASE_URL can't redirect calls
    elif provider == "custom":
        if not base_url:
            raise ConfigError("LLM_PROVIDER=custom needs ANTHROPIC_BASE_URL, e.g. https://llm-gateway.example.com")
        if not base_url.startswith(("https://", "http://")):
            raise ConfigError(f"ANTHROPIC_BASE_URL must start with https:// (got {base_url!r}).")
        if not (api_key or auth_token):
            raise ConfigError("LLM_PROVIDER=custom needs one credential: ANTHROPIC_AUTH_TOKEN (bearer token) "
                              "or ANTHROPIC_API_KEY (x-api-key).")
        if api_key and auth_token:
            raise ConfigError("Set only one of ANTHROPIC_API_KEY and ANTHROPIC_AUTH_TOKEN for a custom endpoint.")
        base_url = base_url.rstrip("/")
    else:
        raise ConfigError(f"LLM_PROVIDER must be 'anthropic' or 'custom' (got {provider!r}).")

    return ModelConfig(
        provider=provider, base_url=base_url, api_key=api_key, auth_token=auth_token,
        model=get("CLAUDE_MODEL") or DEFAULT_MODEL,
        eval_model=get("CLAUDE_EVAL_MODEL") or DEFAULT_EVAL_MODEL,
        custom_headers=_parse_headers(get("ANTHROPIC_CUSTOM_HEADERS") or ""),
        disable_betas=(get("CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS") or "") in ("1", "true", "True"),
    )


def anthropic_client(cfg: ModelConfig | None = None) -> Any:
    """An anthropic.Anthropic client for the raw Messages API loop (M3a)."""
    import anthropic
    cfg = cfg or load_config()
    return anthropic.Anthropic(api_key=cfg.api_key, auth_token=cfg.auth_token, base_url=cfg.base_url,
                               default_headers=cfg.custom_headers or None)


def sdk_env(cfg: ModelConfig | None = None) -> dict[str, str]:
    """Environment for the Claude Code runtime the Agent SDK starts (ClaudeAgentOptions.env)."""
    cfg = cfg or load_config()
    env = {
        "ANTHROPIC_BASE_URL": cfg.base_url,
        "ANTHROPIC_API_KEY": cfg.api_key or "",
        "ANTHROPIC_AUTH_TOKEN": cfg.auth_token or "",
        "ENABLE_TOOL_SEARCH": "false",   # 6 small tools: load them all upfront
    }
    if cfg.custom_headers:
        env["ANTHROPIC_CUSTOM_HEADERS"] = "\n".join(f"{k}: {v}" for k, v in cfg.custom_headers.items())
    if cfg.disable_betas:
        env["CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS"] = "1"
    return env


def _ping_sdk(cfg: ModelConfig) -> str:
    """One short turn through the Agent SDK and the Claude Code runtime, with no tools."""
    import asyncio
    from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query

    async def go() -> str:
        opts = ClaudeAgentOptions(model=cfg.model, env=sdk_env(cfg), tools=[], setting_sources=[], max_turns=1)
        async for message in query(prompt="Reply with the single word OK.", options=opts):
            if isinstance(message, ResultMessage):
                if message.is_error:
                    raise RuntimeError(message.result or message.subtype)
                return (message.result or "").strip()
        return ""
    try:
        return asyncio.run(asyncio.wait_for(go(), timeout=90))
    except asyncio.TimeoutError:
        raise RuntimeError("no answer within 90 s: check ANTHROPIC_BASE_URL, the network/VPN and the model name") from None


def main() -> int:
    """Show the settings (secret masked). --ping: 1-token raw API request. --ping-sdk: 1 turn via the Agent SDK."""
    import sys
    try:
        cfg = load_config()
    except ConfigError as e:
        print(f"Config problem: {e}")
        return 1
    print(cfg.describe())
    status = 0
    if "--ping" in sys.argv:
        try:
            reply = anthropic_client(cfg).messages.create(model=cfg.model, max_tokens=1,
                                                          messages=[{"role": "user", "content": "ping"}])
            print(f"Raw API OK: {cfg.model} answered (stop_reason={reply.stop_reason}).")
        except Exception as e:  # show the endpoint's own error: wrong URL, credential or model name
            print(f"Raw API check failed: {type(e).__name__}: {str(e)[:300]}")
            status = 1
    if "--ping-sdk" in sys.argv:
        try:
            print(f"Agent SDK OK: the runtime answered {_ping_sdk(cfg)[:40]!r}.")
        except Exception as e:
            print(f"Agent SDK check failed: {type(e).__name__}: {str(e)[:300]}")
            print("  If the endpoint rejects extra request fields, set CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1 in .env.")
            status = 1
    return status


if __name__ == "__main__":
    raise SystemExit(main())
