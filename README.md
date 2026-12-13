# Oʻahu

Built with GPT 6.3 Astra.

A 57-second 3D flight through Kaʻaʻawa Valley, over the ridge at Kualoa and down to the reef. The camera banks through Hanauma Bay, rises past the Hyatt Regency in Waikīkī and pulls out to the entire island before descending toward the North Shore.

[![Kualoa from above](docs/v3-valley.jpg)](https://github.com/dylanchauhan/oahu/releases/tag/v3.0.0)

**[Download the 4K film](https://github.com/dylanchauhan/oahu/releases/download/v3.0.0/Oahu-V3.mp4)** · [Project ZIP](https://github.com/dylanchauhan/oahu/archive/refs/tags/v3.0.0.zip) · [Flight plan](docs/flight.md) · [Data and sky credits](docs/terrain.md)

| Hanauma Bay | Waikīkī |
|---|---|
| ![Hanauma](docs/v3-bay.jpg) | ![Waikīkī](docs/v3-city.jpg) |
| **Oʻahu** | **Sunset** |
| ![Island](docs/v3-island.jpg) | ![Last light](docs/v3-sunset.jpg) |

## Inside the flight

Blender Cycles renders the opening six seconds. Unity and Cesium compute the regional camera tracks for the Metal flyovers. Ten animated camera paths traverse five regional meshes and a whole-island elevation model. The Metal renderer projects survey imagery onto the ground, extrudes building polygons and shades windows, tree crowns, water and the sky. Clouds come from panoramic environments. The skyline uses municipal footprints, with estimates for missing heights and procedural facades. Trees, birds, surfers and wave motion are stylized.

The soundtrack is *Trade Winds*, an original stereo instrumental generated in [Python](src/score.py). The [wahoo](models/ono.glb) is a separate animated model.

## Rebuild the cinema edition

[Follow the v3 rendering guide](docs/cinema.md) to recreate the Blender opening, use the included Cesium camera data or generate new samples in Unity, and assemble all ten shots. The download is a 57-second HEVC film with stereo audio. Its SHA-256 is `032dadf0232fa6b58495d7ff2138a85955dbfb91d51abc285743cbc0a8c81364`.

## Metal-only preview and alternate render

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

The original [v1 release](https://github.com/dylanchauhan/oahu/releases/tag/v1.0.0) used live footage and photographs. Its build script and credits remain available for archival use. The project structure takes inspiration from [Watershed](https://github.com/Leonxlnx/watershed).
