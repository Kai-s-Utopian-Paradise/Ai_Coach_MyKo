"""Root-level shim so `import src_content_filter` keeps working. See src/content_filter.py."""
from src.content_filter import DEFAULT_BLACKLIST, check_safe

__all__ = ["check_safe", "DEFAULT_BLACKLIST"]
