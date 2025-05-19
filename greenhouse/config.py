import os
from configparser import ConfigParser

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.ini')

_parser = ConfigParser()
if os.path.exists(CONFIG_PATH):
    _parser.read(CONFIG_PATH)

def get_api_key() -> str:
    """Return Greenhouse API key from env or config file."""
    key = os.getenv('GREENHOUSE_API_KEY')
    if key:
        return key
    if _parser.has_section('greenhouse') and _parser.has_option('greenhouse', 'api_key'):
        return _parser.get('greenhouse', 'api_key')
    raise RuntimeError('Greenhouse API key not found. Set GREENHOUSE_API_KEY or config.ini')

API_BASE_URL = os.getenv('GREENHOUSE_API_BASE_URL', 'https://harvest.greenhouse.io/v1')
