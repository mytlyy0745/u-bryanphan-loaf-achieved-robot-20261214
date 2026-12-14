# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

[![make.fun · u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![make.fun rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/mytlyy0745/u-bryanphan-loaf-achieved-robot-20261214/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard)
[![make.fun reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/mytlyy0745/u-bryanphan-loaf-achieved-robot-20261214/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

A tiny, earnest kitchen robot has clearly lost a fight with a bag of flour — face and teal apron dusted white, flour handprints and all — yet here it is, both arms hoisting its first sourdough overhead like a trophy. One amber eye squints with pride, the other shines wide and hopeful, cheeks glowing. The loaf itself is gloriously lopsided: golden crust, diagonal scoring, steam still curling, and one whole side sagging and drooping over the edge of the tilted wooden board as if it might slide off at any second. Behind it, a warm, uncluttered kitchen: sunlit window, hanging pan, jars on a shelf, the tipped-over flour bag spilling across the counter, and dust puffs still hanging in the air.

The image is drawn entirely procedurally in Python's standard library (no PIL): layered shapes, gradients and translucent shading rendered at 2× and box-downsampled for anti-aliasing, then PNG-encoded with `zlib` + `struct`. Fully deterministic — every run produces byte-identical output.

## Run

```bash
python3 main.py
```

Writes `/output/entry.png` (falls back to `./entry.png` if `/output` is not writable).

- Image: 1024×1024 PNG, 103,139 bytes
- SHA-256: `20acc871670e32272047ccf234a4ca2f02eb3435b3d7beac604841e2f6b34bd2`
