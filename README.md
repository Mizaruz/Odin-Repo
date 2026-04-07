# Tinder Bot

Auto-swipe, AI-powered chat, and profile curation — all driven by Claude.

> **Note:** This uses Tinder's unofficial API. Automation violates Tinder's ToS and may result in account suspension. Use at your own discretion.

## Features

| Command | What it does |
|---------|-------------|
| `swipe` | Fetches recommendations and likes/passes using Claude profile analysis |
| `chat open` | Sends personalized opening messages to new matches |
| `chat reply` | Reads incoming messages and replies in your voice |
| `chat show` | Lists all matches + conversation status |
| `profile show` | Displays your current Tinder profile |
| `profile bio` | Claude writes you an improved bio |
| `profile variants` | Generates 3 bio options to pick from |

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Get your Tinder auth token

The bot needs your Tinder auth token. Here's how to get it:

**Method A — Browser DevTools (easiest):**
1. Open [tinder.com](https://tinder.com) in Chrome/Firefox
2. Log in to your account
3. Open DevTools → Network tab
4. Filter requests to `api.gotinder.com`
5. Click any request → Headers → look for `X-Auth-Token`

**Method B — Charles Proxy / mitmproxy (mobile):**
1. Set up mitmproxy on your desktop
2. Route your phone's traffic through it
3. Open the Tinder app and look for `X-Auth-Token` in requests to `api.gotinder.com`

### 3. Configure

```bash
cp .env.example .env
```

Edit `.env` and fill in:
- `TINDER_TOKEN` — your auth token from step 2
- `ANTHROPIC_API_KEY` — from [console.anthropic.com](https://console.anthropic.com)
- Your personal details (`YOUR_NAME`, `YOUR_BIO`, `CHAT_STYLE`, etc.)

## Usage

```bash
# Swipe on 30 recommendations with AI analysis
python main.py swipe -n 30

# Swipe without AI (faster, uses like-rate from .env)
python main.py swipe --no-ai

# Show all matches
python main.py chat show

# Send opening messages to up to 15 new matches
python main.py chat open -l 15

# Reply to incoming messages
python main.py chat reply

# Do openers + replies in one command
python main.py chat auto

# View your profile
python main.py profile show

# Get Claude to write you a better bio
python main.py profile bio

# Generate 3 bio options to choose from
python main.py profile variants
```

## Configuration Reference

| Variable | Default | Description |
|----------|---------|-------------|
| `TINDER_TOKEN` | — | Required. Your Tinder auth token |
| `ANTHROPIC_API_KEY` | — | Required. Anthropic API key |
| `MAX_SWIPES` | 50 | Max swipes per `swipe` run |
| `DEFAULT_LIKE_RATE` | 0.7 | Like rate when `AI_SWIPE_ANALYSIS=false` |
| `AI_SWIPE_ANALYSIS` | true | Use Claude to analyze profiles before swiping |
| `YOUR_NAME` | — | Your name (used in chat context) |
| `YOUR_BIO` | — | Brief self-description for Claude's context |
| `CHAT_STYLE` | witty | Tone: `casual`, `witty`, `genuine`, `flirty` |
| `TARGET_AUDIENCE` | — | Describe your ideal match (helps bio generation) |

## Architecture

```
main.py                  CLI entry point (Click)
tinder_bot/
  config.py              Env-based config
  tinder_api.py          Unofficial Tinder API client
  swiper.py              Recommendation fetching + like/pass logic
  chatter.py             Opener generation + reply logic
  profile_manager.py     Profile view + bio generation
```

All AI features use **Claude Opus 4.6** with adaptive thinking for best quality.
