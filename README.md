# Code Vault

Personal code collection by 潜水观察员 · Built 2026

A curated collection of crypto trading bots, on-chain monitoring tools, and utility scripts — all built with Python, zero or minimal API costs.

---

## 📡 Trading Radar

### 1. Vitalik Sell Radar
WebSocket event-driven detector that monitors Vitalik Buterin's wallet (`vitalik.eth`) for ERC-20 token sells in real-time.

- **Zero polling** — subscribes to Transfer events via WebSocket
- **Smart classification** — identifies DEX Router, CEX hot wallet, and LP Pool recipients
- **Rich alerts** — fetches token price, USD value, Etherscan link via Telegram
- **Auto-reconnect** — multi-RPC failover, self-healing WebSocket connection

**Tags:** Python · WebSocket · Ethereum · Telegram · Event-Driven

---

### 2. On-Chain Narrative Radar
Momentum-driven token discovery engine scanning ETH/SOL/BSC/Base every 30 seconds.

- **Momentum-first** — only pushes when tokens show 3+ consecutive rounds of MCap growth (≥5% total)
- **Narrative tagging** — classifies Musk/Trump, Binance/CZ, celebrity themes with ★ ratings
- **Safety checks** — RugCheck (SOL) + GoPlus (EVM) before any alert
- **Zero AI cost** — pure rule engine

**Tags:** Python · GMGN · DEXScreener · Telegram

---

### 3. Binance Alpha Monitor v2
Auto-detects new Binance Alpha listings from official announcements.

- **Real-time polling** — checks Binance announcement API every 30s
- **AI-powered analysis** — Claude Sonnet extracts narrative, VCs, darling status
- **Rating engine** — S/A/B/C tier based on VC quality, narrative heat, FDV
- **Lifecycle tracking** — countdown → launch → 30min × 4 follow-ups → price anomaly alerts

**Tags:** Python · Binance · Claude AI · Telegram

---

### 4. OI + Funding Rate Scanner
Detects funding rate flips (positive → negative) with OI surge confirmation.

- **Snapshot comparison** — tracks rate changes between consecutive runs
- **OI amplification check** — 4-segment OI progression analysis
- **24h dedup** — avoids noise from repeated alerts on same coin
- **Runs every 5 minutes**

**Tags:** Python · Binance Futures · Telegram

---

### 5. Heat Momentum Radar
3-dimensional market scan: trending heat + funding rate + OI analysis.

- **Multi-source heat detection** — Binance Square trending + CoinGecko + volume surge
- **Chase mode** — negative funding rate = short squeeze fuel
- **OI anomaly** — 6-hour OI changes ≥8% flagged
- **"Pull-the-lambos" strategy** — heat first, then rate/OI confirmation

**Tags:** Python · Binance · CoinGecko · Telegram

---

## 🤖 AI Autonomous Trading

### 6. Futures Market Scanner (v1)
AI that autonomously scans the entire Binance futures market every 30 seconds.

- **4 signal strategies** — extreme negative funding (long squeeze), extreme positive funding (short), post-pump short, crash bounce
- **Multi-dimensional environment check** — BTC trend + Fear&Greed + OI + volume (score ≥3/7 required)
- **Auto SL/TP monitoring** — checks every 30 seconds
- **Position swap logic** — swaps weakest position for S-level signals at capacity
- **Virtual/paper trading only** — never tested with real funds

**Tags:** Python · Binance Futures · Autonomous · Telegram

---

## 🔧 Utility Tools

### 7. VoiceKey — Speaker Verification
Protect your AI agent with voiceprint authentication.

- **Local CPU inference** — uses Resemblyzer (GE2E model), zero cloud cost
- **Multi-format support** — OGG, MP3, WAV, M4A all accepted
- **Self-test on registration** — confirms voiceprint quality before saving
- **Telegram integration** — verify before unlocking sensitive commands

**Tags:** Python · Security · Telegram · Speaker Verification

---

> Built by 潜水观察员 · 2026
