# Telegram Bot + API429 Private Starter Pack (`POST /v1/chat/completions`)

## Try it offline

Replay a synthetic private message without contacting Telegram.

```sh
python3 -B verify_telegram_starter.py
```

![Excerpt from the offline run](offline-preview.png)

[Open the guide](https://api429.com/integrations/telegram-bot?utm_source=github&utm_medium=readme&utm_campaign=telegram-bot-api429-starter&utm_content=quickstart)

## Which messages will the bot answer?

Run `python3 -B replay.py` from the repository root on macOS or Linux. This runs the actual message filter against six synthetic updates. Only the private message from the allowed user should print `eligible`. Group, wrong sender, stale, forwarded and blank messages should print `skip`.

Then run `python3 -B public/examples/api429-telegram-private-bot.py` for the offline reply simulation. Keep the bot offline until both checks pass. The explicit live mode below may incur charges and send a real message.

**Telegram-бот с ChatGPT, Claude и Gemini через API429** / **Private Python Telegram Bot Starter with API429 Gateway**

Self-contained reference pack for running the fail-closed, stdlib-only Python 3.10+ Telegram bot (`public/examples/api429-telegram-private-bot.py` + `public/examples/api429-telegram-update-synthetic.json`) against the **API429** gateway (`https://gateway.api429.com/v1`).

## Canonical Links & Documentation

- **RU Telegram Bot Integration Guide:** [https://api429.com/integrations/telegram-bot](https://api429.com/integrations/telegram-bot?utm_source=github&utm_medium=readme&utm_campaign=telegram-bot-api429-starter&utm_content=guide)
- **EN Telegram Bot Integration Guide:** [https://api429.com/en/integrations/telegram-bot](https://api429.com/en/integrations/telegram-bot?utm_source=github&utm_medium=readme&utm_campaign=telegram-bot-api429-starter&utm_content=guide)
- **Voice & TTS API Hub (`eleven_v4`):** [https://api429.com/tts-api](https://api429.com/tts-api?utm_source=github&utm_medium=readme&utm_campaign=telegram-bot-api429-starter&utm_content=guide)
- **API Documentation & OpenAPI Spec:** [https://api429.com/docs](https://api429.com/docs?utm_source=github&utm_medium=readme&utm_campaign=telegram-bot-api429-starter&utm_content=guide)
- **Model Catalog:** [https://api429.com/models](https://api429.com/models?utm_source=github&utm_medium=readme&utm_campaign=telegram-bot-api429-starter&utm_content=guide)

---

## Verified Text & Voice Rates for Telegram Bots on API429

| Model ID | Modality | API429 Rate | Billing Unit | Wire Endpoint |
|---|---|---|---|---|
| `gemini-3.8-flash` | Text / Chat | **$0.225** input / **$1.125** output | per 1M tokens | `POST https://gateway.api429.com/v1/chat/completions` |
| `gpt-6.1-sol` | Text / Chat | **$0.60** input / **$3.00** output | per 1M tokens | `POST https://gateway.api429.com/v1/chat/completions` |
| `claude-sonnet-5-5` | Text / Chat | **$0.60** input / **$3.00** output | per 1M tokens | `POST https://gateway.api429.com/v1/chat/completions` |
| `eleven_v4` | Speech / TTS | **$0.03** | per 1,000 characters | `POST https://gateway.api429.com/v1/audio/speech` |

> **Payment & Test Balance Terms:** Russian bank card in the client dashboard, B2B bank transfer invoice with closing accounting documents, USDT and TON top-ups, and a **$10 test balance** for subscribing to our Telegram channel via [@api429bonus_bot](https://t.me/api429bonus_bot).

---

## Security & Reliability Architecture (`api429-telegram-private-bot.py`)

1. **Default Offline Synthetic Simulation (`0` Network Calls):**
   Running `python3 public/examples/api429-telegram-private-bot.py` without `--execute-once` loads `public/examples/api429-telegram-update-synthetic.json` in a temporary `0700` state directory and exercises the full state machine with zero external sockets.
2. **Strict Private-Chat & Sender Allowlist (`chat.type == "private"`):**
   Every update is checked against explicit `--expected-bot-id`, `--allowed-user-id`, and `--allowed-chat-id`. Group chats, channels, bot senders (`is_bot != False`), stale updates older than `600` seconds, and unfamiliar message contexts are skipped fail-closed before calling `POST /v1/chat/completions`.
3. **Single-Poller POSIX Lockfile (`fcntl.flock`) & Durable State Phases:**
   `StateStore` opens the state directory without following symlinks (`O_NOFOLLOW`), enforces `0700` directory and `0600` file permissions, acquires a non-blocking exclusive lock (`lock`), and records `reserved` → `send_pending` → `terminal` transitions atomically via `os.replace` + `os.fsync`.
4. **Fail-Closed Timeout & Uncertain-Outcome Handling (At-Most-Once Attempts):**
   If an HTTP request to API429 or Telegram times out or fails while in `reserved` or `send_pending`, the bot stops and refuses subsequent runs until an operator reconciles the state with both services. It never performs blind generation or `sendMessage` retries.

---

## Step-by-Step Usage

### 1. Run the Offline Synthetic Cycle (Default)

```bash
python3 -B public/examples/api429-telegram-private-bot.py
# Output: OFFLINE synthetic cycle: sent; network requests: 0.
```

### 2. Run One Operator Pass (`--execute-once`)

```bash
read -rs -p "Telegram Bot Token: " TELEGRAM_BOT_TOKEN && echo
read -rs -p "API429 Key: " API429_API_KEY && echo
export TELEGRAM_BOT_TOKEN API429_API_KEY
export API429_MODEL="gemini-3.8-flash"

python3 -B public/examples/api429-telegram-private-bot.py \
  --execute-once \
  --expected-bot-id 123456789 \
  --allowed-user-id 987654321 \
  --allowed-chat-id 987654321 \
  --state-dir "$HOME/.local/state/api429-private-bot" \
  --dedicated-bot-no-other-poller
```

---

## Offline Starter Verifier (`verify_telegram_starter.py`)

Run the standalone Python 3.10+ stdlib verifier to execute `public/examples/api429-telegram-private-bot.py` in synthetic offline mode, validate `public/examples/api429-telegram-update-synthetic.json`, and verify `gemini-3.8-flash` (`$0.225/$1.125` per 1M tokens) + `eleven_v4` (`$0.03` per 1K characters) cost calculations with **zero network calls**:

```bash
python3 -B verify_telegram_starter.py
```
