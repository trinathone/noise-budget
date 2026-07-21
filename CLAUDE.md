# noise-budget — CLAUDE.md

## What it is
A tool that takes your headphones' noise cancellation spec + current room dB level and tells you exactly how loud you can safely listen before hitting hearing-damage thresholds, with a daily exposure timer.

## Why it exists
OSHA and WHO both define hearing damage thresholds by time + dB. ANC headphones reduce ambient noise by 20-40 dB but most people have no idea what they're actually exposing themselves to. A dev in a loud coworking space (75 dB) wearing Sony WH-1000XM5s (30 dB ANC) listening at "50% volume" can still be driving 80+ dB into their ears for 8+ hours — past safe limits. There's no tool that combines ANC offset + listening level + time → safe/unsafe verdict. GitHub issues on audio tools, HN threads on hearing damage ("I destroyed my hearing with ANC headphones" - Ask HN 2024).

## Stack
- FastAPI + Python 3.11
- Single-page HTML UI (all in static/index.html)
- Dark theme: background #0d1117, accent #00ff88, danger #ff4444, warning #ffaa00
- Port: 8010
- No external CSS frameworks — vanilla CSS + JS only
- NO database — all calculations are stateless

## File structure
```
noise-budget/
├── main.py                  # FastAPI app
├── requirements.txt
├── static/
│   └── index.html           # Complete single-page UI
└── README.md
```

## API Endpoints

### GET /health
Response: `{"status": "ok", "service": "noise-budget"}`

### POST /api/calculate
Request body:
```json
{
  "anc_db": 25,              // ANC reduction in dB (0-40)
  "room_db": 75,             // Ambient room noise in dB
  "volume_pct": 60,          // Headphone volume 0-100%
  "headphone_model": "Sony WH-1000XM5",  // optional string
  "hours_per_day": 8         // planned listening hours
}
```

Response:
```json
{
  "effective_db": 78.5,          // dB reaching your ears
  "safe_hours_per_day": 2.0,     // max safe exposure (NIOSH formula)
  "verdict": "UNSAFE",           // SAFE / BORDERLINE / UNSAFE
  "verdict_reason": "At 78.5 dB you get 2 hrs/day safe. You planned 8 hrs.",
  "osha_limit_db": 90,
  "who_limit_db": 85,
  "niosh_limit_db": 85,
  "daily_dose_pct": 400,         // % of safe daily dose consumed
  "recommendations": [
    "Lower volume to 45% to stay safe for 8 hrs",
    "Take a 15-min break every 90 mins",
    "At current settings: safe for max 2 hrs today"
  ],
  "volume_to_be_safe": 45        // volume% needed for safe full-day listening
}
```

### POST /api/headphones
Returns preset ANC values for common headphones:
Request: `{"search": "sony"}`
Response:
```json
{
  "matches": [
    {"name": "Sony WH-1000XM5", "anc_db": 30, "max_volume_db": 103},
    {"name": "Sony WH-1000XM4", "anc_db": 28, "max_volume_db": 103}
  ]
}
```

### GET /api/presets
Returns all headphone presets as JSON list.

## Calculation logic (implement in main.py)

### Volume to dB mapping
Most headphones max out at 100-110 dB SPL at max volume.
`listening_db = max_volume_db * (volume_pct / 100)`
(use 103 dB as default max if model unknown)

### Effective dB at ear
`effective_db = listening_db` (volume dominates; room noise audible only if room_db > listening_db - 10)
If room_db > (listening_db - 10): listener typically cranks volume higher — warn about this.

### NIOSH safe exposure time formula
Safe hours = 8 / (2 ^ ((effective_db - 85) / 3))
Below 85 dB: safe for unlimited (cap display at "16+ hours")
Above 85 dB: calculate hours

### Daily dose percentage
`daily_dose_pct = (hours_per_day / safe_hours) * 100`
- < 100%: SAFE
- 100-150%: BORDERLINE
- > 150%: UNSAFE

### Volume to be safe calculation
Find volume% where effective_db = 85 for given max_volume_db.
`safe_volume = (85 / max_volume_db) * 100`

## Headphone presets database (hardcode in main.py)
```python
HEADPHONE_PRESETS = [
    {"name": "Sony WH-1000XM5", "anc_db": 30, "max_volume_db": 103},
    {"name": "Sony WH-1000XM4", "anc_db": 28, "max_volume_db": 103},
    {"name": "Apple AirPods Pro 2", "anc_db": 29, "max_volume_db": 102},
    {"name": "Apple AirPods Max", "anc_db": 31, "max_volume_db": 105},
    {"name": "Bose QC45", "anc_db": 27, "max_volume_db": 103},
    {"name": "Bose QC Ultra", "anc_db": 30, "max_volume_db": 103},
    {"name": "Samsung Galaxy Buds Pro", "anc_db": 26, "max_volume_db": 101},
    {"name": "Jabra Evolve2 85", "anc_db": 26, "max_volume_db": 104},
    {"name": "Generic/Unknown", "anc_db": 0, "max_volume_db": 103},
    {"name": "No ANC Headphones", "anc_db": 0, "max_volume_db": 110},
    {"name": "Earbuds (no ANC)", "anc_db": 0, "max_volume_db": 105},
]
```

## UI design (static/index.html)

Full dark theme. Single page. No page reloads.

Layout:
```
[Header: "🎧 Noise Budget" tagline: "Know before your ears pay the price"]

[Two-column on desktop, stack on mobile]

LEFT PANEL — Inputs:
  - Headphone selector: dropdown of presets + "Custom" option
  - If Custom: manual ANC dB input (slider 0-40) + max volume dB input
  - Room noise: slider 40-100 dB with labels (Library=40, Office=60, Café=70, Street=80, Concert=100)
  - Volume: large slider 0-100% with live dB readout
  - Hours per day: number input (default 8)
  - [Calculate button — accent green]

RIGHT PANEL — Results (hidden until first calculation):
  - Big verdict badge: SAFE (green) / BORDERLINE (orange) / UNSAFE (red)
  - Effective dB: large number display
  - Safe hours today: "X hours Y minutes"
  - Daily dose meter: horizontal bar 0-400%+ color coded
  - Recommendations: 2-3 bullet points
  - "Safe volume for all-day listening: X%"
  
[Bottom: Reference table — WHO 85dB/8hr, NIOSH 85dB/8hr, OSHA 90dB/8hr]
```

JS behavior:
- Volume slider shows live dB estimate as you drag
- Room noise slider shows live label as you drag
- Headphone dropdown auto-fills ANC value
- On Calculate: POST to /api/calculate, animate result panel in
- Verdict badge pulses (CSS animation) on UNSAFE

Colors:
- bg: #0d1117
- card bg: #161b22
- border: #30363d
- text primary: #e6edf3
- text secondary: #8b949e
- accent: #00ff88
- SAFE: #00ff88
- BORDERLINE: #ffaa00
- UNSAFE: #ff4444
- slider thumb: #00ff88

## NVIDIA NIM (import inside functions only)
Do NOT import at module level. Inside endpoint functions:
```python
from keys.api_keys import NVIDIA_API_KEY
```
This app does NO LLM calls — it's pure calculation. No NIM needed.

## Rules
- DO NOT start the server
- DO NOT make any API calls during build
- Run `python3 -m py_compile main.py` at the end — must pass with 0 errors
- static/index.html must exist and be complete
- README.md must exist
- requirements.txt must include: fastapi, uvicorn, python-multipart
