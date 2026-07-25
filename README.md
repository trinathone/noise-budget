<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=6,11,20&height=180&section=header&text=NOISE-BUDGET&fontSize=42&fontColor=fff&animation=twinkling&fontAlignY=32&desc=Know%20exactly%20how%20loud%20is%20safe%20—%20SAFE%2FUNSAFE%20verdict%20with%20daily%20budget&descAlignY=55&descSize=14"/>

[![GitHub Stars](https://img.shields.io/github/stars/trinathone/noise-budget?style=for-the-badge&color=f59e0b)](https://github.com/trinathone/noise-budget)
[![License](https://img.shields.io/badge/license-MIT-22c55e?style=for-the-badge)](LICENSE)

</div>

---

## The Problem

You crank your ANC headphones to 60% in a loud café and figure you're fine because the noise-cancelling is doing its job. It isn't — the volume you dial in is still driving 80+ dB straight into your ears for hours, past what OSHA and WHO call safe. Nobody tells you this until the ringing starts.

## What It Does

Takes your headphone model, room noise level, volume, and daily listening hours, and returns a SAFE / BORDERLINE / UNSAFE verdict with exactly how many hours you have left today.

## How It Works

- Maps your volume % to actual dB SPL using per-headphone max-volume specs (11 presets: Sony, Apple, Bose, Samsung, Jabra)
- Applies the NIOSH noise-dose formula — `safe hours = 8 / (2 ^ ((dB − 85) / 3))` — every 3 dB above 85 halves your safe listening time
- Compares your planned hours against the safe-hours budget to compute a daily dose %
- Returns concrete recommendations: what volume to drop to, when to take breaks
- Fully stateless — no database, one calculation endpoint

## Quick Start

```bash
pip install -r requirements.txt
uvicorn main:app --port 8010
```

Open http://localhost:8010

## API / Usage

```bash
curl -X POST http://localhost:8010/api/calculate \
  -H "Content-Type: application/json" \
  -d '{"anc_db": 30, "room_db": 75, "volume_pct": 60, "headphone_model": "Sony WH-1000XM5", "hours_per_day": 8}'
```

```bash
curl -X POST http://localhost:8010/api/headphones -d '{"search": "sony"}'
curl http://localhost:8010/api/presets
curl http://localhost:8010/health
```

## Safety thresholds used

WHO: 85 dB / 8 hrs · NIOSH: 85 dB / 8 hrs · OSHA: 90 dB / 8 hrs

## Tech Stack

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)

---

<div align="center">
<sub>Built by <a href="https://github.com/trinathone">Neo (Trinath)</a> · AI/ML Engineer</sub>
</div>
