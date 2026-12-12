# Kualoa Ranch

A 57-second flight across Oʻahu. The camera clears the trees at Kualoa, turns toward Mokoliʻi, follows the Waikīkī beachfront and climbs above Honolulu. A satellite view takes in the island before a North Shore surf break, shave ice at Matsumoto’s and sunset on the water.

[![The Kualoa ridgeline](docs/jump.jpg)](https://github.com/dylanchauhan/kualoaranch/releases/tag/v1.0.0)

**[Download the 4K film · 268 MB](https://github.com/dylanchauhan/kualoaranch/releases/download/v1.0.0/Kualoa-Ranch.mp4)** · [Animated wahoo model](https://raw.githubusercontent.com/dylanchauhan/kualoaranch/main/models/ono.glb)

**[Download the project ZIP](https://github.com/dylanchauhan/kualoaranch/archive/refs/heads/main.zip)** · [Sources and credits](docs/sources.md) · [Shot list](docs/shots.md)

| Waikīkī and the Hyatt Regency | Honolulu |
|---|---|
| ![The beachfront towers](docs/hyatt.jpg) | ![The Honolulu panorama](docs/city.jpg) |
| **Oʻahu from above** | **Inside the break** |
| ![Satellite relief](docs/island.jpg) | ![Surfer on a wave](docs/surf.jpg) |
| **Haleʻiwa** | **Last light** |
| ![Matsumoto Shave Ice](docs/ice.jpg) | ![Sunset and surfers](docs/dusk.jpg) |

## How it was made

This is a hybrid of drone footage, photography and a 3D terrain render. A camera jump arcs above the trees. Titles recognize four films shot at Kualoa. The city reveal moves across two real aerial photographs by Edmund Garman from December 2014. Those frames preserve the skyline as photographed, including the Hyatt Regency Waikiki Beach towers. The shop sequence also uses still photographs.

The island shot traces rays through a height field with a Landsat color texture. Camera movement, water blending and color response are in [flight.metal](shaders/flight.metal). The supporting [wahoo model](src/ono.py) is an optional animated GLB for use in Blender. The marine insert in the film shows real dolphins.

The 17 shots follow **Trade Winds**, an original instrumental score generated in Python. At 100 BPM each beat spans 36 frames. The 60 fps master retimes footage from several source rates. The Haleʻiwa shots use an upscaled 1080p source with repeated frames.

## Rebuild on Apple silicon

Use macOS with Metal, VideoToolbox, the Xcode Command Line Tools, Python 3.14, curl, Avenir Next and Baskerville. Dependencies include NumPy, Pillow and FFmpeg via imageio-ffmpeg. Allow several GB of free space. The asset script fetches licensed originals from the credited hosts into a local cache. Keep the credits with the film.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.fetch
clang++ -O3 -std=c++17 -fobjc-arc -framework Foundation -framework Metal src/camera.mm -o cache/camera
python -m src.score
python build.py motion surface finish
```

The movie is written to `release/Kualoa-Ranch.mp4`. To rerender one shot while keeping the rest of the cache, run `python build.py island finish`. Generate the separate fish with `python src/ono.py`.

## Delivery

The checked master has 3,420 frames of 3840 × 2160 HEVC at 60 fps, BT.709 color and 48 kHz stereo AAC. Its SHA-256 is `7080c35a91dddac6de4861aa7638287a30ac678111f592e8899ad404f9a40781`. Hardware encoding can produce different bytes on another Mac.

Run `python -m src.verify Kualoa-Ranch.mp4 --original` from the project directory to verify the downloaded film. For your own render, use `python -m src.verify release/Kualoa-Ranch.mp4`.

The project layout follows [Watershed](https://github.com/Leonxlnx/watershed), with a build script, editable shots, shaders, score and a gallery of frames.
