# 🎧 Noise Budget

Ever cranked your ANC headphones up in a loud café and wondered if you were wrecking your hearing? You were probably right.

Most people have no idea how much sound is actually hitting their eardrums. Your Sony XM5s cancel 30 dB of noise — great. But if you then crank to 60% volume in a loud office, you're still pushing 80+ dB into your ears for 8 hours straight. That's past the WHO safe limit. This tool tells you exactly what's happening and when to stop.

## Real use cases

1. You work in a loud coworking space (75 dB) and wear ANC headphones all day — enter your headphones + volume + hours, get a SAFE/UNSAFE verdict with exactly how many hours you have left today.
2. You take the subway (85 dB) and want to know what volume is safe for a 90-minute commute — the tool shows you what % to set and how long you're actually fine.
3. You're buying headphones and want to know which has better hearing safety (AirPods Pro 2 vs Sony XM5) — compare ANC specs side by side.
4. You feel ringing after a long call session — look up exactly why, and what to change tomorrow.

## How it works

1. Pick your headphones from the list (or enter custom specs)
2. Set your room noise level (library → street → concert)
3. Drag volume to where you actually listen
4. Enter how many hours a day you wear them
5. Get a verdict: SAFE, BORDERLINE, or UNSAFE — plus exact safe hours and what volume to use instead

The math is the NIOSH noise dose formula: `safe hours = 8 / (2 ^ ((dB - 85) / 3))`. Every 3 dB above 85 cuts your safe listening time in half.

## Quick start

```bash
pip install -r requirements.txt
uvicorn main:app --port 8010
```

Open http://localhost:8010

## Safety thresholds used

- WHO: 85 dB for 8 hours/day
- NIOSH: 85 dB for 8 hours/day  
- OSHA: 90 dB for 8 hours/day

## Headphone presets included

Sony WH-1000XM5, XM4 · Apple AirPods Pro 2, AirPods Max · Bose QC45, QC Ultra · Samsung Galaxy Buds Pro · Jabra Evolve2 85 · Generic + custom

## Stack

FastAPI · Python 3.11 · single-page HTML/JS · no database · port 8010
