import json
from pathlib import Path

CONFIG_PATH = Path('config/zoom.json')


def load_config(path: Path = CONFIG_PATH) -> dict:
    """Load Zoom configuration from a JSON file."""
    if not path.exists():
        raise FileNotFoundError(f"Config file '{path}' not found")
    with path.open() as f:
        data = json.load(f)
    required = {'api_key'}
    missing = required - data.keys()
    if missing:
        raise KeyError(f"Missing required config keys: {', '.join(missing)}")
    return data
