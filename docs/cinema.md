# Oʻahu • Cinema build

The opening follows the floor of Kaʻaʻawa Valley for 360 frames. Blender Cycles renders the terrain and canopy against a Poly Haven sky. For the rest of the flight the Metal engine renders survey meshes, four Blender tree crowns, water and city geometry. Unity 6.7 and Cesium for Unity 1.27 sample the regional camera positions and targets on WGS84. The orbital shot uses a separate island-scale curve. See [survey credits](terrain.md) and [shot timings](flight.md).

The buildings use surveyed footprints and procedural materials. Heights, surf, wildlife and tree geometry are approximate. The Haleʻiwa shot stays airborne. No Google tiles, Cesium ion login or API keys are needed.

## Render on an Apple silicon Mac

Use the Python environment described in the README, Blender 5.3, Xcode command line tools and FFmpeg with VideoToolbox. Run from a fresh checkout. The batches script checks each half second before discarding its temporary JPEGs. It can run alongside the Blender animation in a second terminal.

```sh
export FFMPEG="$(python3 -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())')"
export BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
python3 -m engine.prepare
python3 -m engine.inputs
python3 -m src.score
cp data/rail.csv cache/rail.csv
"$BLENDER" -b --factory-startup --python-exit-code 1 -P engine/canopy.py
mkdir -p cache/valley
(cd cache && "$BLENDER" -b --factory-startup --python-exit-code 1 -P ../engine/sculpt.py -P ../engine/opening.py)
python3 -m engine.batches
python3 fly.py cinema
python3 -m src.verify release/Oahu-V3.mp4
```

## Regenerate the camera samples

For a custom camera path, run `python3 -m engine.rail` and open a Unity project in a direct child folder of the checkout. Use Unity 6000.7.0f1 with Pipeline 1.1.0 and [Cesium for Unity 1.27.0](https://github.com/CesiumGS/cesium-unity/releases/tag/v1.27.0). In that project run `unity command script eval --file ../engine/Flight.cs` to replace cache/rail.csv. The generated table contains 2,988 regional samples including the opening reference track. Blender uses its own camera for that opening.
