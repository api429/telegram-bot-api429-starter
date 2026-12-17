"""Show which synthetic Telegram updates qualify for a private reply."""
import json
import runpy
from pathlib import Path
from types import SimpleNamespace

folder = Path(__file__).parent / "public" / "examples"
bot = runpy.run_path(str(folder / "api429-telegram-private-bot.py"))
sample = json.loads((folder / "api429-telegram-update-synthetic.json").read_text())
message = sample["message"]
config = SimpleNamespace(user_id=456, chat_id=456)
cases = [
    ("private", {}, True),
    ("group", {"chat": {"type": "group", "id": 456}}, False),
    ("another user", {"from": {"id": 999, "is_bot": False}}, False),
    ("stale", {"date": 1}, False),
    ("forward", {"forward_origin": {}}, False),
    ("empty", {"text": " "}, False),
]
for label, fields, expected in cases:
    update = dict(sample, message={**message, **fields})
    ok = bot["eligible"](update, config, message["date"] + 1)
    print(label, "eligible" if ok else "skip")
    if ok != expected:
        raise SystemExit("Unexpected filter decision")
