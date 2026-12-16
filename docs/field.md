# Field cut • production notes

The edit follows a 100 BPM score. Each beat spans 36 frames. The camera climbs from the forest to the cliffs, crosses the reef and follows the Waikīkī shoreline. A 396-frame Metal render pulls back over the island before the cut to the waves.

## Shot list

The links credit the original creators under the [Pexels license](https://www.pexels.com/license/). The ranch, shoreline and city footage is intercut with illustrative stock. In particular, the pasture, wildlife and surf scenes do not establish a precise location. The film does not verify a particular Hyatt tower or show the Matsumoto storefront.

Start (s) | Subject | Camera or renderer
---:|---|---
0.0 | Rainforest | [Advancer Drones](https://www.pexels.com/video/12628488/)
3.6 | Farmland | [Daniel Torobekov](https://www.pexels.com/video/17047303/)
6.0 | Cattle in pasture | [Tom Fisk](https://www.pexels.com/video/2766950/)
8.4 | Kualoa cliffs | [Daniel Torobekov](https://www.pexels.com/video/18377034/)
13.8 | Kualoa fishpond | [Daniel Torobekov](https://www.pexels.com/video/17185535/)
17.4 | Dolphins | [Jess Loiterton](https://www.pexels.com/video/4328537/)
19.8 | Hanauma Bay | [Aaron Hairston](https://www.pexels.com/video/26317752/)
22.8 | Turtle | [Zane Holmes](https://www.pexels.com/video/17486815/)
25.8 | Swimmers and boats | [Jess Loiterton](https://www.pexels.com/video/4328782/)
28.2 | Palms and beachfront | [Jess Loiterton](https://www.pexels.com/video/4612067/)
30.6 | Waikīkī hotels | [Jess Loiterton](https://www.pexels.com/video/7498577/)
34.2 | Honolulu skyline | [Jess Loiterton](https://www.pexels.com/video/4328787/)
37.2 | Diamond Head | [Advancer Drones](https://www.pexels.com/video/12628495/)
40.2 | Oʻahu from above | Metal terrain and clouds
46.8 | Breaking surf | [Jess Loiterton](https://www.pexels.com/video/4612082/)
49.8 | Surfer | [Daniel Torobekov](https://www.pexels.com/video/15456590/)
52.2 | Sunset | [Jess Loiterton](https://www.pexels.com/video/4782220/)

## Rebuild on Apple silicon

Start in a fresh checkout because the standalone island render writes release/Oahu.mp4. Use Python 3.14, Xcode command line tools and FFmpeg with HEVC VideoToolbox support. Allow space for the original footage and intermediates. Media downloads depend on the upstream files matching the hashes in [the manifest](../data/footage.json).

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
export FFMPEG="$(python3 -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())')"
python3 -m engine.prepare
python3 -m src.score
python3 -m src.media
python3 fly.py 6
mv release/Oahu.mp4 cache/field/island.mp4
python3 -m src.field
python3 -m src.verify release/Oahu-V4.mp4
```

The [edit list](../src/field.py) sets in points, beat lengths and grades. Footage at 25–60 fps plays one source frame per output frame, accelerating lower-rate material. Use `--original` with the verifier only for the downloaded film. A hardware re-encode can have a different checksum.
