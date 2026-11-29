import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import pytest

@pytest.fixture(autouse=True)
def _isolate_data(tmp_path, monkeypatch):
    for k in ("NTFY_TOPIC", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"): monkeypatch.delenv(k, raising=False)
    """לא נוגעים בתיקיית data האמיתית: כל הכתיבות של הבוט והבדיקות הולכות לתיקייה זמנית"""
    import bot, crypto
    d = tmp_path / "data"; d.mkdir()
    monkeypatch.setattr(bot, "DATA", d); monkeypatch.setattr(bot, "STATE_FILE", d / "state.json"); monkeypatch.setattr(bot, "JOURNAL", d / "journal.csv")
    monkeypatch.setattr(crypto, "DATA", d); monkeypatch.setattr(crypto, "STATE_FILE", d / "state_crypto.json"); monkeypatch.setattr(crypto, "JOURNAL", d / "journal_crypto.csv")
    monkeypatch.chdir(tmp_path)


# Lab-only dependencies (numpy) are not installed in CI / on the live bot. A lab test that needs them must not break the trading
# workflows (their pytest step gates every session): skip such test files when numpy is missing.
def _needs_numpy(path):
    import re
    try: text = pathlib.Path(path).read_text(encoding="utf-8")
    except OSError: return False
    if re.search(r"^\s*(import|from)\s+numpy", text, re.M): return True
    root = pathlib.Path(__file__).parent.parent
    for m in re.finditer(r"^\s*(?:import|from)\s+(lab_\w+|sweep\w*|portfolio_test\w*)", text, re.M):
        f = root / f"{m.group(1)}.py"
        if f.exists() and re.search(r"^\s*(import|from)\s+numpy", f.read_text(encoding="utf-8"), re.M): return True
    return False

def pytest_ignore_collect(collection_path, config):
    try: import numpy  # noqa: F401
    except ImportError:
        p = pathlib.Path(str(collection_path))
        if p.name.startswith("test_") and p.suffix == ".py" and _needs_numpy(p): return True
    return None
