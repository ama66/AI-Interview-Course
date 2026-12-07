import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from payguard.ledger import Ledger, money       # noqa: E402
from payguard.model import get_model            # noqa: E402
from payguard.tools import build_tools           # noqa: E402


def banner(text: str):
    print(f"\n=== {text} ===")
