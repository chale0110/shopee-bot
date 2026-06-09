<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/NLP-TF--IDF-blue" alt="NLP">
  <img src="https://img.shields.io/badge/OCR-Tesseract-green?logo=tesseract" alt="OCR">
  <img src="https://img.shields.io/badge/Automation-pywinauto-orange" alt="Automation">
  <img src="https://img.shields.io/badge/License-MIT-yellow" alt="License">
</p>

<h1 align="center">OmniSell — Cross‑Border E‑Commerce Automation Platform</h1>
<p align="center"><b>24/7 autonomous bot for Shopee stores with Indonesian NLP, OCR‑powered quick replies, ad budget orchestration, and flash sale engine.</b></p>

---

## What It Does

| Module | Capability | Schedule |
|--------|-----------|----------|
| **Duoke Auto‑Reply** | OCR reads Duoke quick‑reply panel → TF‑IDF semantic match against 53 Indonesian templates → auto‑click send | Polls every 5–15 s |
| **Ad Recharge** | Auto top‑up Shopee ads with PIN‑secured payment flow | Daily 07:30 / 14:00 / 17:00 (UTC+8) |
| **Flash Sale Engine** | Duplicate campaign → set stock per slot → select all variations → enable → confirm. Loops through all time slots. | On‑demand / cron |
| **BigSeller Ship** | Refresh → filter "Awaiting Shipment" → check orders → click "Arrange Order" | Polls every 10–20 min |
| **Anti‑Detection** | Bézier‑curve mouse movement, randomized keystroke timing, idle pauses, work‑hour gating — mimics human operator behavior. | Always on |

---

## Architecture

```
┌─────────────────────────────────────────────────┐
│                    OmniSell                      │
├─────────────────────────────────────────────────┤
│  main.py                    Entry point          │
│  config.yaml                All config            │
│  calibrate.py               One‑time screen setup │
├─────────────────────────────────────────────────┤
│  src/                                           │
│  ├── duoke_reply/   OCR + NLP semantic match     │
│  ├── ad_recharge/   Shopee ad top‑up             │
│  ├── flash_sale/    Flash sale automation        │
│  ├── bigseller_ship/ Auto order fulfillment      │
│  ├── scheduler/     APScheduler cron jobs        │
│  ├── anti_detect/   Human‑like input simulation  │
│  ├── browser/       Zhanfu browser controller    │
│  └── notifier/      Telegram alerts              │
├─────────────────────────────────────────────────┤
│  data/                                         │
│  ├── duoke_qr_map.json    53 quick‑reply entries │
│  ├── quick_replies.json   Local fallback replies │
│  └── learned_replies.json Learned patterns       │
└─────────────────────────────────────────────────┘
```

---

## Key Tech

- **Indonesian NLP** — TF‑IDF weighted word overlap with group‑aware classification (5 intent groups: Purchase, Shipping, After‑sales, Review, Returns)
- **OCR Integration** — PyTesseract reads Duoke's desktop client UI in real‑time, extracting Chinese quick‑reply titles and matching them against Indonesian customer messages
- **Desktop Automation** — pywinauto + pyautogui control Zhanfu (站斧) browser with Indonesian IP, since Zhanfu exposes no CDP or Local API
- **Scheduling** — APScheduler for daily recharge + Flash Sale windows + health checks
- **Graceful Degradation** — Falls back to local JSON quick‑reply database if OCR fails; Telegram push for unmatched messages; auto‑restart on crash

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. One‑time calibration (record screen positions)
python calibrate.py

# 3. Configure Telegram (optional)
# Edit config.yaml with your bot_token and chat_id

# 4. Run
python main.py
```

### Install as Windows Service (24/7 background)

```
# Run as Administrator
install_service.bat
```

---

## Calibration

The bot works by screen‑coordinate automation. Run `calibrate.py` **once** to record all UI element positions. Data persists in `calibration.json`. Re‑calibrate only when the UI layout changes.

| Section | Points | Target Page |
|---------|--------|-------------|
| Ad Recharge | 9 | Shopee Seller Center → Ad Center |
| Flash Sale | 10 | Seller Center → Flash Sale |
| Duoke Reply | 8 | Duoke client → any chat |
| BigSeller | 5 | BigSeller → Awaiting Shipment |

---

## Duoke Semantic Engine

```
Customer message (Indonesian)
         │
         ▼
   OCR reads chat area
         │
         ▼
   Step 1: Intent Classification
   ┌──────────────────────────────┐
   │ "ongkir" "pengiriman" → 发货 │
   │ "stock" "harga" "ready" → 购买│
   │ "rusak" "baterai" "error" → 售后│
   │ "terima kasih" "bintang" → 评价 │
   │ "refund" "cancel" "kembali" → 退货│
   └──────────────────────────────┘
         │
         ▼
   Step 2: TF‑IDF match within group
         │
         ▼
   Click quick‑reply send button
         │
         ▼  (no match)
   Push to Telegram for manual handling
```

> **Pro tip:** The bot learns. When you manually reply via Telegram, the response goes into `learned_replies.json` and is used for future matches.

---

## Configuration

All settings in `config.yaml`:

```yaml
duoke:
  work_hours_start: "08:00"     # Auto‑reply window
  work_hours_end: "23:00"
  max_replies_per_hour: 30     # Rate limiter to avoid detection
  min_confidence: 0.15         # Match threshold

ad_recharge:
  budget_amount: 50000         # IDR per recharge
  ad_pin: "050125"             # Payment PIN
  schedules: ["07:30", "14:00", "17:00"]

flash_sale:
  campaign_stock: 5            # Units per variation
  slot_count: 3                # Time slots per day
  slot_offset_y: 45            # Pixel gap between slot checkboxes
```

---

## Limitations & Warnings

- **Platform Detection Risk** — Shopee bans automated tools. The anti‑detection layer reduces risk but cannot eliminate it. Use responsibly.
- **Coordinate‑Dependent** — UI changes require re‑calibration.
- **Zhanfu Browser Required** — Cross‑border Indonesian IP routing only works via Zhanfu (站斧). CDP connection not supported.

---

## License

MIT © 2026 Chale Chen

---

<p align="center">
  <sub>Built for real e‑commerce at scale. Not a demo.</sub>
</p>
