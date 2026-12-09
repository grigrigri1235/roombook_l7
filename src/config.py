"""Settings, read once from config/default.json."""
import json
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "default.json"

_settings = None


def load_config():
    """Return all settings as a dict."""
    global _settings
    if _settings is None:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            _settings = json.load(f)
    return _settings
# w3.4 timing 1
# w3.4 timing 2
# w3.4 timing 3
