# Oʻahu

Generated entirely by Astra 6.3.

A 57-second 3D flight through Kaʻaʻawa Valley, over the ridge at Kualoa and down to the reef. The camera banks through Hanauma Bay, rises past the Hyatt Regency in Waikīkī and pulls out to the entire island before descending toward the North Shore.

[![Kualoa from above](docs/v2-kualoa.jpg)](https://github.com/dylanchauhan/kualoaranch/releases/tag/v2.0.0)

**[Download the 4K film](https://github.com/dylanchauhan/kualoaranch/releases/download/v2.0.0/Oahu.mp4)** · [Project ZIP](https://github.com/dylanchauhan/kualoaranch/archive/refs/tags/v2.0.0.zip) · [Flight plan](docs/flight.md) · [Data and sky credits](docs/terrain.md)

| Hanauma Bay | Waikīkī |
|---|---|
| ![Hanauma](docs/v2-bay.jpg) | ![Waikīkī](docs/v2-city.jpg) |
| **Oʻahu** | **Sunset** |
| ![Island](docs/v2-island.jpg) | ![Last light](docs/v2-sunset.jpg) |

## Inside the flight

Ten animated camera paths traverse five regional meshes and a whole-island elevation model. The Metal renderer projects survey imagery onto the ground, extrudes building polygons and shades windows, tree crowns, water and the sky. Clouds come from panoramic environments. The skyline uses municipal footprints, with estimates for missing heights and procedural facades. Trees, birds, surfers and wave motion are stylized.

The soundtrack is *Trade Winds*, an original stereo instrumental generated in [Python](src/score.py). The [wahoo](models/ono.glb) is a separate animated model.

## Build on an Apple silicon Mac

Use the Xcode Command Line Tools, Python 3.14, curl and a few GB of free disk space. The scripts use NumPy, Pillow, mapbox-earcut, Metal, FFmpeg and VideoToolbox. Preparation downloads survey data and environment maps into the local cache.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m engine.prepare
python -m src.score
python fly.py preview
python fly.py
python -m src.verify release/Oahu.mp4
```

The preview writes three views per shot to `cache/p001.jpg` through `cache/p030.jpg`. The final render outputs 3840 × 2160 HEVC at 60 fps with 48 kHz stereo AAC. Change [the flight curves](engine/tour.py) and run the preview again to test a different route.

The original [v1 release](https://github.com/dylanchauhan/kualoaranch/releases/tag/v1.0.0) used live footage and photographs. Its build script and credits remain available for archival use. The project structure takes inspiration from [Watershed](https://github.com/Leonxlnx/watershed).
