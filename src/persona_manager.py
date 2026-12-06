"""
Persona manager: loads a persona and applies its content rules.

Persona files live in personas/<name>.yaml (looked up next to the repo first,
then the current working directory). A flat personas_<name>.yaml at the root
also works.
"""
import re
from pathlib import Path

import yaml

from .content_filter import check_safe

REPO_ROOT = Path(__file__).resolve().parent.parent


def _candidate_paths(name):
    for base in (REPO_ROOT, Path.cwd()):
        yield base / "personas" / f"{name}.yaml"
        yield base / f"personas_{name}.yaml"


class PersonaManager:
    def __init__(self, persona_name="sensual"):
        self.persona = self.load_persona(persona_name)
        self.idle = self.persona.get("standby_on_idle", False)

    def load_persona(self, name):
        for path in _candidate_paths(name):
            if path.exists():
                try:
                    return yaml.safe_load(path.read_text()) or {}
                except Exception as e:
                    raise RuntimeError(f"Failed to parse persona file {path}: {e}")
        raise FileNotFoundError(
            f"Persona file not found for '{name}'. "
            f"Create personas/{name}.yaml or personas_{name}.yaml at the repo root."
        )

    def request_allowed(self, text, explicit_consent=False):
        safe, reason = check_safe(text)
        if not safe:
            return False, f"Blocked by content filter: {reason}"

        if self.persona.get("consent_required") and not explicit_consent:
            return False, "This persona requires explicit consent to engage in restricted modes."

        lowered = (text or "").lower()
        for k in self.persona.get("disallowed_content", []) or []:
            # underscores in rule names match spaces or underscores in text
            pattern = r"\b" + re.escape(k.lower()).replace("_", r"[\s_]+") + r"\b"
            if re.search(pattern, lowered):
                return False, f"Disallowed by persona rule: {k}"

        return True, "Allowed"

    def handle_request(self, text, explicit_consent=False):
        if self.idle and not (text or "").strip():
            return {"status": "idle", "message": "Standing by. Send a focused request to continue."}

        allowed, msg = self.request_allowed(text, explicit_consent=explicit_consent)
        if not allowed:
            return {"status": "blocked", "message": msg}

        # Response generation is delegated to the coach / listener layer.
        return {"status": "ok", "message": "Allowed", "persona": self.persona.get("name")}


__all__ = ["PersonaManager"]
