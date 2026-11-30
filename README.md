# kindle-board

A daily e-ink whiteboard for a jailbroken Kindle Paperwhite (11th gen).

Every morning the Kindle wakes at 05:00, downloads today's images over Wi-Fi,
shows a kids' question of the day (with a riddle, a mission, an encouraging
quote and the San Jose weather), then goes back to sleep. Pressing the power
button flips to the answer page.

## How it works

| Part | What it does |
|---|---|
| `content/pool.json` | 28 days of questions, answers, missions and riddles, plus 14 quotes. Days rotate by date. |
| `render/render.py` | Draws the 1236×1648 grayscale question (`-am.png`) and answer (`-pm.png`) pages, with weather from Open-Meteo. |
| `.github/workflows/daily.yml` | Runs every day at 03:30 PST, renders today + the next 2 days, and force-pushes the PNGs to the `images` branch. |
| `kindle/whiteboard.sh` | Scriptlet for the Kindle. Copy to the Kindle's `documents` folder and tap **Whiteboard** in the library. |

## Add more questions

Append entries to `content/pool.json` (`topic`, `ill`, `q`, `a`, `mission`, `riddle`).
`ill` is one of: octopus, moon, bee, giraffe, bird, clock, sky, cloud, desert, cake, maths, bubbles.

## Run locally

```bash
pip install pillow   # also needs the Noto CJK fonts
python render/render.py --days 2 --out out
```

## On the Kindle

- Exit whiteboard mode: hold the power button ~15 seconds to restart.
- Logs: `board/log.txt` on the Kindle drive.
