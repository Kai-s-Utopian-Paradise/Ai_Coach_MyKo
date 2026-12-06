"""
Lightweight content filter for Ai-Coach-Mico.

check_safe(text) -> (allowed: bool, reason: str)

- Blocks only the terms in the blacklist. The default list is the one the
  project has always shipped with; override it with `private_adult_mode.blacklist`
  in nsfw_config.yaml (an empty list turns the blacklist off).
- Optionally calls an external moderation endpoint if one is configured.
  Placeholder endpoints (example.com style hosts) are skipped, and every
  external failure is fail-open so the coach keeps working offline.
"""
import re
from pathlib import Path
from typing import Tuple

try:
    import yaml
except ImportError:  # pragma: no cover - pyyaml is in requirements
    yaml = None

DEFAULT_BLACKLIST = ["bdsm"]
REPO_ROOT = Path(__file__).resolve().parent.parent


def _load_config() -> dict:
    for cfg_path in (Path.cwd() / "nsfw_config.yaml", REPO_ROOT / "nsfw_config.yaml"):
        if cfg_path.exists() and yaml is not None:
            try:
                return yaml.safe_load(cfg_path.read_text()) or {}
            except Exception:
                return {}
    return {}


def _blacklist_regex(terms):
    terms = [t for t in terms if t]
    if not terms:
        return None
    return re.compile(r"\b(" + "|".join(re.escape(t) for t in terms) + r")\b", re.IGNORECASE)


def _is_placeholder(endpoint: str) -> bool:
    return bool(re.search(r"://([^/]*\.)?example(\.[a-z]+)?(/|:|$)", endpoint))


def _call_moderation(endpoint: str, text: str) -> Tuple[bool, str]:
    try:
        import requests
    except ImportError:
        return True, "requests unavailable; skipping moderation"

    try:
        resp = requests.post(endpoint, json={"text": text}, timeout=3)
        if resp.status_code != 200:
            return True, f"moderation_unavailable_status:{resp.status_code}"
        data = resp.json()
        if isinstance(data, dict):
            return bool(data.get("allow", True)), data.get("reason", "external_moderation")
        return True, "unexpected_moderation_response"
    except Exception as e:  # network errors are fail-open
        return True, f"moderation_error:{e}"


def check_safe(text: str) -> Tuple[bool, str]:
    if not text:
        return True, "ok"

    cfg = (_load_config().get("private_adult_mode") or {})
    terms = cfg.get("blacklist", DEFAULT_BLACKLIST)
    regex = _blacklist_regex(terms or [])
    if regex:
        m = regex.search(text)
        if m:
            return False, f"blacklist:{m.group(0)}"

    endpoint = cfg.get("moderation_endpoint")
    if endpoint and not _is_placeholder(endpoint):
        allowed, reason = _call_moderation(endpoint, text)
        if not allowed:
            return False, f"external_moderation:{reason}"

    return True, "ok"


__all__ = ["check_safe", "DEFAULT_BLACKLIST"]
