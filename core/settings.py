"""API keys and other local settings.

Keys are read from environment variables, which can be set in a ``.env``
file at the project root. A ``config.py`` with the same names still works
for older setups.
"""

import os

from dotenv import load_dotenv

from core.storage import ROOT

load_dotenv(ROOT / ".env")


def get_key(name):
    value = os.getenv(name)
    if value:
        return value

    try:
        import config
    except ImportError:
        return None

    value = getattr(config, name, None)
    if value and not value.startswith("YOUR_"):
        return value
    return None
