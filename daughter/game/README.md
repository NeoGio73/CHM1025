# Daughter: the game (build steps 2 to 4)

All six stations as plain rooms, with working terminals, dose, checkpoints, an ending, the debrief and the completion code. It is playable from start to finish. The look (lighting, fog, glow, post effects and quality tiers) is carried over from the approved look test in `../look-test/`.

## Run it

```
cd daughter/game
npm install
npm run dev
```

Then open http://localhost:5179/.

| URL | What it does |
|---|---|
| `/` | Auto: picks a quality tier, then the title screen |
| `/?tier=ultra` (or `high`, `medium`, `low`) | Starts on that tier |
| `/?webgl` | Forces the WebGL 2 backend |
| `/?fresh` | Ignores the saved game |
| `/?station=4` | **Dev server only.** Starts at station 4 with stations 1 to 3 solved. It does nothing in the published build. |

`npm run build` writes the static site to `dist/` (not committed). The copy served on GitHub Pages is `../play/`. To update it, run `npx vite build --outDir ../play --emptyOutDir`.

## Keys

WASD move · mouse look (or drag with the button held if the mouse is not captured) · E use · F flashlight · Esc pause or close a terminal.

## The route

| Station | Room | What the student does |
|---|---|---|
| 1 · 16.1 | Entry hall | Matches six radiation symbols (Table 16.2), then takes the lightest protection that stops each of three leaking sources (alpha, beta, gamma) to open three barriers |
| 2 · 16.2 | Records vault | Balances four equation locks: alpha, beta and positron (side vaults, random order and nuclides), then gamma or a bombardment reaction (exit) |
| 3 · 16.3 | Monitoring station | Takes the Geiger counter and dosimeter, matches the six units to activity, absorbed dose and biological damage, and does one conversion (1 Gy = 100 rad or 1 Sv = 100 rem). The dosimeter goes live. |
| 4 · 16.4 | Hot corridor | Reads the source log (random isotope from Table 16.7 and P-32), works out how many half-lives bring it down to the posted safe level, and advances the corridor clock. Crossing early costs a large dose. |
| 5 · 16.5 | Infirmary | Picks the radioisotope for three patient charts (Tc-99m, I-131, F-18) from a shelf of six, then answers why short half-lives are used in the body to get the control room key |
| 6 · 16.6 | Control room | Sorts six statements into fission or fusion, completes the U-235 fission equation, lowers the control rods (they absorb neutrons), then completes Pb-210 → Bi-210 → Po-210 → Pb-206 |

Each station is 1 point. Wrong answers cost 2 mSv once the dosimeter is live (station 3 on), never points. At 50 mSv the screen fades to white, "You were evacuated." appears and the player restarts at the last checkpoint.

## Files

| File | What is in it |
|---|---|
| `src/config.js` | Names, scoring, dose limit, code prefix, and `codeRegistered` (true: the code's key is in the private checker) |
| `src/questions.js` | All chemistry, with the slide each fact comes from |
| `src/radio.js` | All radio lines; each is voiced from `public/audio/radio/<key>.mp3` (see `src/voice.js`) and shown as a caption |
| `src/audio.js` | Every sound except the voice: the counter, doors, terminals, footsteps, the chair, the air in each room, and the echo (see Sounds below) |
| `src/voice.js` | Plays the radio clips through an old-tape filter (radio band, wobble) with a real recorder's keys and tape hiss around them; the caption follows the clip's length, and a line without a clip is a caption only. The ending waits for the last line |
| `src/stations.js` | Terminal puzzles and checks |
| `src/level.js` | Graybox rooms, doors, terminals, lights, dose sources (the gameplay layout) |
| `src/art.js` | Loads the Blender rooms over the graybox, their baked ambient occlusion on Medium and Low, and their baked light maps on Low |
| `src/engine.js` | Renderer, tiers, post-processing (from the look test) |
| `src/code.js` | The completion code |
| `src/main.js` | Player, interaction, dose, checkpoints, saving, title and ending |

## Art (build step 4)

All six areas are modelled in Blender (`../art/facility.blend`, kept out of git) and exported to `public/models/*.glb` (11 MB). `src/art.js` loads each room and hides the graybox under it; walkable areas, collision, dose shielding and terminals still come from `src/level.js`. If a model fails to load, that room falls back to the graybox. The published copy in `../play/` loads the models from `../game/public/models/`, so they are stored once.

## Glimpses (build step 5)

`src/glimpses.js` loads `public/models/chair.glb` (the rocking chair, the shape sitting in it, and the shape standing) and runs the glimpses. Lights-on mode hides all of them.

- Glimpse 1, entry hall: when the gamma barrier opens, the empty chair rocks and creaks at the end of the hall, and stops the moment the flashlight reaches it.
- Glimpse 2, hot corridor: during the corridor clock's time skip the chair moves to the middle of the hot corridor, facing the player, with the shape in it against a faint blue glow. After half a second in view (with a clear line of sight) the shape is gone and the empty chair rocks and creaks.
- Glimpse 3, control room: when the infirmary's exit opens, the chair is beside the core door and the shape stands in front of the decay console. It is a dose occluder (it lets through 12% of the core's radiation), so the counter is almost silent on the line from the doorway to the console. It turns to face the player only while they are not looking. When the player uses the console after lowering the rods, it steps aside (1.5 s), the counter climbs, and the equations open.
- The ending: the view turns to the chair, which rocks once more and stops, empty.

Each glimpse happens once per run (`state.glimpse1`, `state.glimpse2`, `state.glimpse3`). The shape is unlit and near-black; on Ultra and High its edge bends what is behind it, like heat haze.

## Baked ambient occlusion (Medium and Low)

Ultra and High darken corners and contact points on screen (SSGI, GTAO). Medium and Low get the same darkening from ambient occlusion baked in Blender: one 2048 × 2048 greyscale texture per room in `public/models/ao/` (1.9 MB in all), mapped through each room's third UV set (`uv2`). `src/art.js` multiplies the surface colour by it (strength 0.9, contrast 1.8), so it darkens every light on the surface, as GTAO does on High. The textures are only downloaded the first time Medium or Low is used. Doors, pickups, the chair and the shape move, so they are left out of the bake and get none.

To rebake after changing a room, export it from `../art/facility.blend` with `export_room('<ROOM>', '<game>/public/models/<room>.glb', ao=dict(npy_path='<art>/ao/<room>.npy', res=2048), lm=dict(npy_path='<art>/lightmap/<room>.npy', res=2048, samples=1024))` (text blocks `export.py`, `ao.py` and `lightmap.py`; both bakes run on the GPU in about 10 seconds), then run `python ../art/ao/convert.py <room>` and `python ../art/lightmap/convert.py <room>`. The model, its AO and its light maps must always be exported together, since the bakes' UV layout is made fresh each time.

## Baked light maps (Low)

On Low the rooms' static surfaces take the light of the ceiling lamps and the two blue glows from light maps baked in Blender, on the same UV set as the AO. This gives Low what its real-time lamps cannot: soft shadows, and light bounced off the walls. Low runs as fast as before (144 fps, the cap, in every room on the integrated GPU), since those surfaces now evaluate only two real-time lights instead of thirteen.

- **What is baked.** The 8 ceiling lamps, the hot corridor's glow and the core's glow (with the leak under its door), with the positions and candela values from `src/level.js`. A lamp of I candela is a Blender point light of 4πI W, which gives the same light as the game (checked against a test plane).
- **What stays real-time.** The rooms' surfaces take only the flashlight and the faint hemisphere light in real time. Doors, pickups, terminals, the chair and the shape keep all the real-time lights.
- **Texture format.** There is one 1024 × 1024 greyscale texture per room and group of lights, in `public/models/lightmap/` (352 KB in all). A group whose light does not reach a room has no texture there, so there are 8 textures: warm lamps in all six rooms, the hot glow in the hot corridor, the core glow in the control room. `lightmaps.json` gives each texture's scale.
- **It still follows the game.** The baked light follows lamp flicker and lights-on mode (each room follows its own ceiling lamp), the corridor clock, the rods and the ending's fade (`updateLightmaps`, every frame).
- **Matching High.** The ceiling lamps cast no shadows in the game, so in the bake their fittings (shade, cage, bulb) cast none either; otherwise every ceiling would be dark around its lamp. The glowing parts (bulbs, the hot corridor's pellet, the glow strips) cast none for the same reason: the hot corridor's light sits inside its pellet.
- **When it is downloaded.** The light maps are only downloaded the first time Low is used. A room whose maps fail to load keeps its real-time lamps.

## Pre-game review (`../prelab/`)

`../prelab/index.html` is a page to read before playing, built like the Spring to Sea prelab. It has one section for each of 16.1 to 16.6, each with an explorer:
- what stops alpha, beta and gamma;
- what a decay turns a nucleus into, with three equations to fill in;
- a unit converter;
- a decay clock;
- why short half-lives are used in the body;
- a chain reaction with control rods.

Then come "Before you go in" (points, dose, keys, what the game needs) and 15 ungraded self-check questions. On GitHub Pages it is at https://neogio73.github.io/CHM1025/daughter/prelab/, and its "Enter the facility" buttons go to `../play/`. The game's title screen links to it (`#prelabLink` in `index.html`, opening in a new tab so the game stays open; on the dev server the link has nowhere to go).

- **Framing.** It is the facility's radiation-worker orientation, with a short memo from Kessler and a plain out-of-story note. It gives nothing of the story away.
- **Facts.** Every fact is cited to a public source (NRC glossary, EPA, eCFR, DOE, NIH, World Nuclear Association), numbered on the page in order of first use. Nothing comes from the slides.
- **Keep it in step with the game.** The isotopes, half-lives, units, the 2 mSv per wrong answer and the 50 mSv limit match `src/questions.js` and `src/config.js`. If one of those changes, change the page too. The practice equations and self-check questions use different nuclides from the game's terminals where they can.
- **One file.** No images, libraries or downloads. It works on phones, and the animations follow the reduced-motion setting.

## Testing (build step 7)

`test/playthrough.js` plays the whole game through the real terminals on the dev server: it opens each terminal, fills in the right answer and presses Check, walks from room to room, and checks the three glimpses, one wrong answer (2 mSv, no points), an evacuation at the dose limit, the ending, the debrief and the completion code. `tour()` measures the frame rate in each room on each tier. It needs the dev server's `window.__game`, so it does nothing in the published build. In a browser console on `http://localhost:5179/?fresh&tier=high`, after pressing Start:

```
const t = await import( '/test/playthrough.js' ); console.table( ( await t.run() ).steps ); console.table( await t.tour() );
```

The scripts that drive installed browsers with it (Chrome and Edge through Playwright, Firefox through WebDriver BiDi) are kept with the art tools in `../art/devtest/`, outside the repository.

Tested on 2026-11-27, Windows 11:
- **Full playthrough, resumed after a reload at station 3:** Chrome 158 and Firefox 161 on WebGPU and WebGL 2; Edge 158 on WebGPU. All passed with no errors.
- **Inside a cross-origin iframe, as in D2L:** Chrome, both a plain iframe and one sandboxed without `allow-pointer-lock` (dragging to look takes over). On an https parent page the iframe keeps WebGPU.
- **Weak integrated GPU (AMD Radeon, RDNA 2):** the automatic choice settles on Medium (45 to 55 fps), and Low runs at 144. Forced up to High, the in-game safety net lowers the render scale until the game holds 30 fps.
- **Phone screen sizes:** the title and other screens scroll from their top.

- **Light maps on Low (2026-11-28):** full playthrough on Low in Chrome on WebGPU and WebGL 2, with no errors. The baked light follows the flashlight switch, lights-on mode, the corridor clock, the rods and the ending, and Medium and up never download it.

- **Pre-game review page (2026-11-29):** `../art/devtest/run-prelab.mjs` serves the repository as GitHub Pages would and checks every explorer, the citations and the self-check in Chrome on a desktop, on a 375 px phone and with reduced motion. No errors, and no sideways scrolling on the phone. `../art/devtest/run-title-link.mjs` checks the title screen's link to it on a desktop and a phone.

- **Recorded sounds (2026-12-24):** full playthrough on the dev server in headless Chromium (WebGL 2, Low), with no errors and all 83 files loaded. The whole mix was also rendered to a file and measured: nothing clips, and Kessler's voice is as loud as before. The instructor then listened to a preview of it and approved it the same day. The published copy was loaded the way GitHub Pages serves it (`play/`, with its sounds and models in `game/public/`): all 83 sound files, the 7 radio clips and the models loaded, with no errors.
- **Completion code (2026-12-28):** the code has a new key, which is no longer written out in the source. Full playthrough on the dev server in headless Chromium (WebGL 2, Low) with no errors; the code it showed checked out in the instructor's private checker. Codes made before this date no longer check out.
- **A finished run keeps its code (2026-12-28):** after a finished run the title screen offers "Show my completion code", so a student who leaves the last screen can get the same code back without playing again. Checked on the dev server after a full playthrough, and in the published copy.

Still to test: Safari, an old laptop or Chromebook, and the real D2L sandbox course.

## Sounds

Since 2026-12-24 every sound except the voice is a recording of something real, in `public/audio/sfx/` (83 files, 2.1 MB). All of the sources are CC0 and are listed in `../CREDITS.md`.

- **The counter** is a real civil-defense Geiger counter from about 1960. Its click is the same every time, as a real one's is. The game only decides when: the clicks come at random, and their average rate follows the dose rate. Above about 90 clicks per second each click gets a little softer, so a very hot spot does not distort.
- **Place.** Doors, the chair, the rods and the water play from where they are. Each room has its own echo, floor (tile, concrete or linoleum) and mix of ventilation, low rumble and pumps (`ROOMS` in `src/audio.js`).
- **Far away.** Every 26 to 60 seconds something settles or booms 12 to 20 m off, never close, never while a recording is playing, and never in lights-on mode.
- **The corridor clock** runs for 1.9 seconds, and the interlock opens when it stops, so the player sees and hears it open.
- **The mix** is one table (`MIX`, in decibels), and a limiter at the end keeps anything from distorting.
- **Loading.** The files load after the title screen is up. A sound that has not arrived is skipped, except the counter's click, which has a plain stand-in because the player needs it.

## Radio voice

Kessler's 7 lines are AI-generated with Fish Audio (model `s2.1-pro`, licensed voice "Luminous Expressive Female"), MP3 at 64 kbps, 624 KB in all. If a line in `src/radio.js` changes, regenerate its file (same voice and settings: prosody speed 0.95, loudness normalized) or delete it so the line falls back to a caption only.

## Pinned versions

three.js 0.187.0 (r187), Vite 8.3.8.
