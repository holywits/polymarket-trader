"""
Configuration manager for dynamic settings
"""
import re
from pathlib import Path
from typing import Any, Dict

from config import settings


class ConfigManager:
    """Read and update configuration values stored in settings.py"""

    SETTINGS_FILE = Path(settings.__file__)

    @classmethod
    def get_all(cls) -> Dict[str, Any]:
        """Return a dictionary of current settings"""
        # simply return attributes from settings module
        config_vars = {}
        for name in dir(settings):
            if name.isupper():
                config_vars[name] = getattr(settings, name)
        return config_vars

    @classmethod
    def update(cls, updates: Dict[str, Any]) -> None:
        """Update settings.py with new values"""
        file_path = cls.SETTINGS_FILE
        text = file_path.read_text(encoding='utf-8')

        for key, value in updates.items():
            # only uppercase names
            if not key.isupper():
                continue

            # convert value to python literal
            if isinstance(value, str):
                literal = f'"{value}"'
            else:
                literal = repr(value)

            pattern = rf"^({key}\s*=\s*).*$"
            # use a function to avoid backreference issues when the literal
            # begins with digits (e.g. '123' could make '\1123' ambiguous).
            def repl(match):
                return match.group(1) + literal
            text = re.sub(pattern, repl, text, flags=re.MULTILINE)

        file_path.write_text(text, encoding='utf-8')

    @classmethod
    def reload(cls):
        """Reload settings module"""
        import importlib
        importlib.reload(settings)
