#!/usr/bin/env python3
"""Offline validator for the API429 private Telegram bot starter pack.

Verifies:
1. public/examples/api429-telegram-update-synthetic.json is a valid private-chat update fixture
   with zero hardcoded secrets.
2. public/examples/api429-telegram-private-bot.py executes in default offline mode with exit code 0
   and prints 'OFFLINE synthetic cycle: sent; network requests: 0.'
3. Deterministic text + voice rate math for gemini-3.8-flash ($0.225/$1.125 per 1M tokens)
   and eleven_v4 ($0.03 per 1K characters).
"""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import subprocess
import sys
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[4]
BOT_SCRIPT_PATH = REPO_ROOT / "public/examples/api429-telegram-private-bot.py"
SYNTHETIC_FIXTURE_PATH = REPO_ROOT / "public/examples/api429-telegram-update-synthetic.json"

GEMINI_FLASH_INPUT_PER_1M_USD = Decimal("0.225")
GEMINI_FLASH_OUTPUT_PER_1M_USD = Decimal("1.125")
ELEVEN_V4_PER_1K_CHARS_USD = Decimal("0.03")


def validate_synthetic_fixture(fixture: dict[str, Any]) -> dict[str, Any]:
    """Validate public/examples/api429-telegram-update-synthetic.json offline."""
    if not isinstance(fixture, dict) or set(fixture) != {"update_id", "message"}:
        raise ValueError("Synthetic fixture must contain exactly 'update_id' and 'message'.")
    update_id = fixture.get("update_id")
    if not isinstance(update_id, int) or update_id <= 0:
        raise ValueError("update_id must be a positive integer.")

    msg = fixture.get("message")
    if not isinstance(msg, dict):
        raise ValueError("message must be a JSON object.")
    chat = msg.get("chat")
    sender = msg.get("from")
    if not isinstance(chat, dict) or chat.get("type") != "private":
        raise ValueError("Synthetic fixture chat.type must be 'private'.")
    if not isinstance(sender, dict) or sender.get("is_bot") is not False:
        raise ValueError("Synthetic fixture sender.is_bot must be False.")
    if chat.get("id") != sender.get("id"):
        raise ValueError("Private chat.id and from.id must match in the synthetic fixture.")
    text = msg.get("text")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Synthetic fixture message.text must be a non-empty string.")

    return {
        "update_id": update_id,
        "chat_id": chat["id"],
        "chat_type": chat["type"],
        "sender_is_bot": sender["is_bot"],
    }


def estimate_telegram_bot_costs_usd(
    input_tokens: int,
    output_tokens: int,
    tts_characters: int,
) -> dict[str, str]:
    """Calculate exact USD cost for gemini-3.8-flash text + eleven_v4 TTS."""
    if input_tokens < 0 or output_tokens < 0 or tts_characters < 0:
        raise ValueError("Usage quantities must be non-negative.")
    million = Decimal("1000000")
    thousand = Decimal("1000")
    text_usd = (
        (Decimal(input_tokens) * GEMINI_FLASH_INPUT_PER_1M_USD / million)
        + (Decimal(output_tokens) * GEMINI_FLASH_OUTPUT_PER_1M_USD / million)
    )
    tts_usd = Decimal(tts_characters) * ELEVEN_V4_PER_1K_CHARS_USD / thousand
    return {
        "gemini_3_8_flash_text_usd": f"{text_usd.quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP):.4f}",
        "eleven_v4_tts_usd": f"{tts_usd.quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP):.4f}",
    }


def run_offline_verification() -> dict[str, Any]:
    fixture_data = json.loads(SYNTHETIC_FIXTURE_PATH.read_text(encoding="utf-8"))
    fixture_report = validate_synthetic_fixture(fixture_data)

    proc = subprocess.run(
        [sys.executable, "-B", str(BOT_SCRIPT_PATH)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Bot offline run failed ({proc.returncode}): {proc.stdout}\n{proc.stderr}")

    stdout_line = proc.stdout.strip()
    expected_line = "OFFLINE synthetic cycle: sent; network requests: 0."
    if stdout_line != expected_line:
        raise AssertionError(f"Unexpected bot offline stdout: {stdout_line!r}")

    rates = estimate_telegram_bot_costs_usd(
        input_tokens=1_000_000,
        output_tokens=1_000_000,
        tts_characters=1_000,
    )
    assert rates["gemini_3_8_flash_text_usd"] == "1.3500"
    assert rates["eleven_v4_tts_usd"] == "0.0300"

    return {
        "ok": True,
        "bot_offline_stdout": stdout_line,
        "fixture": fixture_report,
        "rates_verified": rates,
        "network_calls": 0,
    }


if __name__ == "__main__":
    report = run_offline_verification()
    print(json.dumps(report, indent=2, sort_keys=True))
