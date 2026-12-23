# The Match King

A two-minute cinematic documentary about Ivar Kreuger, the Swedish financier who controlled most of the world's matches, lent money to governments, and left a quarter of a billion dollars of assets that did not exist.

Every frame is drawn by code in this repository. No generative video or image model is used. Photographs, a 1906 film, a 1924 film, a 1912 share certificate and period matchbox labels are real archive material, listed in [docs/CREDITS.md](docs/CREDITS.md). Facts and links are in [docs/SOURCES.md](docs/SOURCES.md).

| | |
|--|--|
| Picture | 3840 × 2160, 30 fps, 120 s, H.264 |
| Sound | 48 kHz stereo, −14 LUFS, true peak below −1 dBTP |
| Edits | 53, on 52 separately built 3D sets |

## How it works

* `src/engine.py` is a small physically based renderer on OpenGL 3.3. Each frame is the average of 48 full renders with a jittered camera, lens position, time and light position. That one average gives anti-aliasing, true depth of field, true motion blur, soft shadows, ambient occlusion and volumetric light.
* `src/post.py` does the grade, bloom, halation, lens effects and grain, and the eight transitions (burn-through, ink bleed, whip pan, smoke wipe and so on).
* `src/kit.py`, `src/sets.py`, `src/props.py` hold geometry, materials, flames, smoke, 3D type, banknotes, matchboxes and figurines. Photographs become 3D reliefs from depth maps, so they catch light and cast shadows.
* `src/shots_a.py` … `shots_d.py` contain the shots. `src/edit.py` is the cut. `src/timeline.py` turns the narration's word timings into film time, which the shots and effects are placed on.
* `src/papers.py` typesets the documents, map, calendars, newspapers and banknotes.
* `src/mix.py` builds the sound mix.

## Run it

```bash
pip install -r requirements.txt          # Python 3.10+, ffmpeg on the PATH
cd <this folder>
python src/preview.py still.jpg s03@5.1,5.6 s49@115 -w 960 -n 24     # look at single frames
python src/render.py part.mp4 0 90 -w 1280 -n 16                     # frames 0–89 at 720p
python src/render.py film.mp4 0 3600 -w 3840 -n 48                   # the whole film on one machine
```

Rendering at full quality takes about a minute per frame on a 4-core CPU, so the final was made with the `render` workflow in `.github/workflows/render.yml`: 40 chunks on up to 20 machines, about seven and a half hours, after which a few chunks were corrected and rendered again. The same workflow has a `proof` input that renders 4K stills only. Then:

```bash
python src/join.py <folder with c00.mp4 … c39.mp4> out/The_Match_King_4K.mp4
```

Two scripts check the finished file: size, frame timing, frozen frames, joins, loudness and peaks; and large-area flicker, with a limit of three flashes a second (modelled on WCAG 2.3.1, not a certified broadcast test).

```bash
python src/verify.py out/The_Match_King_4K.mp4
python src/flash_check.py out/The_Match_King_4K.mp4
```

Sound needs two extra packages, `scipy pyloudnorm soundfile`, and the music and effects, which are downloaded rather than redistributed here:

```bash
python src/fetch_music.py $(cat src/music_list.txt)
python src/fetch_sfx.py get $(cat src/sfx_list.txt)
python src/mix.py work/mix.wav
```

The narration is already in `assets/vo`. To speak it again with `src/tts.py`, put `SPEECHIFY_API_KEY=…` in a `.env` file.

Other documents: [narration](docs/NARRATION.md), [storyboard](docs/STORYBOARD.md).
