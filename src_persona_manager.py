"""Root-level shim so `import src_persona_manager` keeps working. See src/persona_manager.py."""
from src.persona_manager import PersonaManager

__all__ = ["PersonaManager"]
