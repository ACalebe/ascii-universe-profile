<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./docs/demo-universe-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./docs/demo-universe-light.svg" />
    <img src="./docs/demo-universe-dark.svg" alt="Demo: a dev story told as the creation of a universe in ASCII, ending with an ASCII character waving" width="100%" />
  </picture>
</div>

# ASCII Universe Profile

A GitHub profile README that tells your dev story as **the creation of a universe**, all in ASCII:
a big bang, your first HTML page, the first worlds, a `git log` writing itself, a ship of containers,
a galaxy with every technology you use in orbit, and **you**, made of stardust, waving at the end.

Below it, an **animated dev panel** with real GitHub data: contributions, streak, best month,
languages by number of projects and what you are working on now.

- **No JavaScript, no video, no external service.** Everything is SVG + CSS, so it plays inside the README.
- **Light and dark versions**, picked automatically by the visitor's GitHub theme.
- **All text lives in one file** (`config.json`): every caption, label, commit and planet.
- **The panel updates itself** every day with a GitHub Action.

<sub>Português: [README.pt-BR.md](README.pt-BR.md)</sub>

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./docs/demo-panel-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./docs/demo-panel-light.svg" />
    <img src="./docs/demo-panel-dark.svg" alt="Demo: the animated dev panel" width="100%" />
  </picture>
</div>

## Use it

1. Click **Use this template** and name the new repository **exactly like your GitHub username**
   (that is what makes it your profile README).
2. Clone it and install the two Python dependencies:
   ```sh
   pip install -r requirements.txt
   ```
3. Edit **`config.json`**: your story in the captions, your stack in the galaxy rings,
   your username and projects in `panel`. There is a full Portuguese example in `examples/pt-BR.json`.
4. *(Optional, but it is the best part)* make **your character**. Record a 5–8 second video
   of yourself doing a simple movement (wave, smile, nod) that ends in the same pose it starts.
   No video? Animate a photo of yourself with any image-to-video tool.
   ```sh
   python3 tools/character.py my-video.mp4 --crop 1100:720:180:0   # crop is optional
   ```
   It needs `ffmpeg`. On a Mac it cuts you out of the background with Apple's Vision;
   elsewhere, `pip install rembg onnxruntime` first. Without a character, the last scene
   shows your closing lines instead.
5. Build everything:
   ```sh
   python3 tools/universe.py
   python3 tools/panel.py        # needs `gh auth login` or GH_TOKEN
   ```
6. Swap the guide for your profile and push:
   ```sh
   mv PROFILE.md README.md
   git add -A && git commit -m "my universe" && git push
   ```
7. *(Optional)* For the daily panel update to count private work, create a read-only
   personal access token and save it as the repository secret **`PANEL_TOKEN`**.

## The scenes

Scenes play in the order of `universe.scenes`. Remove, repeat or reorder them freely; each one takes
`seconds`, a `caption` (one or two lines) and `highlight` (words shown in the accent color).

| type | what you see | extra fields |
|---|---|---|
| `genesis` | a blinking cursor, a dot, a big bang and a sky of stars | — |
| `browser` | a browser window drawing your first HTML | `url`, `heading`, `body` |
| `planet` | a spinning planet with a letter on its surface | `letter` |
| `bigtext` | big ASCII letters throwing sparks | `text` |
| `rocket` | a rocket crossing the screen | — |
| `float` | code symbols floating up | `symbols` |
| `gitlog` | a `git log --graph` writing itself | `commits` (`[graph, message]`) |
| `ship` | a container ship sailing by | `top`, `bottom` (container labels), `hull` |
| `galaxy` | your stack orbiting a bright core, inner rings faster | `rings` (lists of names), `accent` |
| `outro` | you, waving, then turning back into stardust | `lines`, `signature` |

Colors can be changed with an optional `"theme": {"dark": {"acc": "#ff7b72"}, "light": {...}}` in the config.

## How it works

Each frame of the animation is a group of `<text>` elements; CSS keyframes switch their visibility,
opacity and transforms on one shared timeline, so the whole film loops in sync. The character is your video,
cut out of the background, turned into characters by brightness, frame by frame.
The galaxy is one CSS rotation per ring, with each label counter-rotated so the text stays upright.

## Credits

Made by [Ariel Calebe](https://github.com/ACalebe). MIT license: use it, change it, make it yours.
If you build your universe with it, a star on this repository is very welcome.
