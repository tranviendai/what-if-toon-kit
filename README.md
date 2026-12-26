# What If Toon Kit

Make 3D cartoon videos by talking to an AI. You describe the idea, the AI writes the script and the scene, and your computer draws the film.

![The example film](docs/robot-coffee.jpg)

You get:

- **More than 190 models**: characters, places and props. See [MODELS.md](MODELS.md).
- **Two ways to draw the same film**: Blender, or just your browser.
- **Real shadows, lamps, fog, and 13 people who can act** in the browser way: see `videos/campfire`.
- **Captions, camera moves, effects, sounds and music**, all timed to the spoken words.
- **Skills and rules** for Claude Code. Other AI coding tools can read the same files.

## See it first

- **[Every model in 3D](https://jzeno.online/toonkit/)**: turn it, pose it, pick your cast.
- **[Your first film in 7 steps](https://jzeno.online/toonkit/guide)**: the simple guide, one step at a time, for Mac and Windows.

Both pages are in this folder too. `python3 kit/make.py models` opens them on your computer.

## Pick a way

| | Blender way | Browser way |
|---|---|---|
| You need | [Blender 5](https://www.blender.org/download/) and [FFmpeg](https://ffmpeg.org/download.html) | Chrome or Edge, and [FFmpeg](https://ffmpeg.org/download.html) |
| The pictures are in | `scene.py` | `scene.js` (Three.js, already included) |
| Look at it live | `python3 kit/make.py open robot-coffee` | `python3 kit/make.py web robot-coffee` |
| Make the film | `python3 kit/make.py render robot-coffee` | `python3 kit/make.py render robot-coffee --web` |
| Time for the 23 s example on our test Mac | about 5 to 6 minutes | about 40 seconds |
| New models | save them for every later video | written in code, or taken from the ones included |

Both use the same script, voice, models and sounds. Not sure? Start with the browser way.

## Start in three steps

1. **Install** Python 3.9 or newer, FFmpeg, and Blender or Chrome.
   - Mac with [Homebrew](https://brew.sh): `brew install ffmpeg` and, if you want Blender, `brew install --cask blender`
   - Windows: `winget install Gyan.FFmpeg` and `winget install BlenderFoundation.Blender`. Type `python` instead of `python3`.
2. **Download** this folder (green Code button, Download ZIP) and open a terminal inside it.
3. **Check and render the example:**

```bash
python3 kit/make.py check
```

```bash
python3 kit/make.py render robot-coffee
```

The film is `videos/robot-coffee/out/final.mp4`. It has no voice yet, on purpose: the voice is yours to add.

## Your first video

The kit works through an AI: give it to Claude first, then type.

| | Claude Code (paid plan, best way) | Free Claude chat ($0, slower) |
|---|---|---|
| Give it the kit | Claude app, **Code** tab, **Local**, **Open folder…**, pick this folder. Or run `claude` in a terminal inside it. | Drop [drop-into-claude.txt](drop-into-claude.txt) into a new chat on [claude.ai](https://claude.ai/new) |
| Who saves and renders | Claude | You: save its two files into `videos/my-video`, run `preview`, show it the picture |

Then type something like:

> Make a 40 second video: What if you never slept again? Use the hero, the bedroom and the ghost. Browser way.

The AI writes the lines, builds the scene, looks at a preview sheet, fixes what looks wrong and renders. Then talk to it like an editor: "zoom in on the clock at 'midnight'", "make the ghost angrier".

New model? Say: "Make a model of a rubber duck with sunglasses."

**Other AIs** (Codex, Cursor, Gemini CLI and so on): most of them read `AGENTS.md`. If yours does not, start with "Read AGENTS.md first."

**By hand:**

```bash
python3 kit/make.py new "What if you never slept again"
```

Change `script.json` and the scene file in the new folder, then use `voice --draft`, `preview` and `render`.

## Add a voice

- **Your own voice, or any voice tool:** save one file per line, named after the line: `videos/my-video/voice/a1.wav`, `a2.mp3` ... Then run `python3 kit/make.py voice my-video`.
- **ElevenLabs:** copy `.env.example` to `.env`, put your own key in it, and put the voice id into `script.json`. `python3 kit/make.py voice my-video --eleven` first shows the number of characters. Nothing is made or paid until you add `--yes`.

The pictures follow the voice, because every moment in a scene is tied to a spoken word. Render again after you add it.

**Keep your key private.** Only put it in `.env`, which git ignores. Never paste it into a chat, a script or a screenshot. Run `python3 kit/make.py scan` before you share your folder.

## A long video

Build it from blocks of about two minutes, each in its own folder, then join them:

```bash
python3 kit/make.py join my-long-film part-01 part-02 part-03
```

The [make-video skill](.claude/skills/make-video/SKILL.md) explains how to plan the blocks.

## What is where

```
videos/     one folder per video: script.json, scene.py or scene.js, voice/, out/
models/     the models, with small pictures
examples/   models made with code: a donut, a well with a bucket, a new character from the hero
kit/        the engine: make.py runs everything
index.html, guide.html   the 3D model page and the step-by-step guide
rules/      how a good video looks
.claude/skills/   make-video, make-model, add-voice
```

## Good to know

- The kit draws the film. It cannot promise views.
- `hero`, `hoodie_kid` and `robot` have poses and faces. The other characters are figures that move, turn, hop and squash.
- The kit was tested on a Mac. Windows and Linux are supported in the code but not tested yet.

## Say thanks

This kit is free, from the YouTube channel [IM.DAI](https://www.youtube.com/@imdai.living). If it helped, please [subscribe](https://www.youtube.com/@imdai.living) and like the video. Your AI invites you at the start and after your first film, and the link is printed after each render. Nothing is locked either way. [SUPPORT.md](SUPPORT.md) has the details, and you can edit it.

## License

[MIT](LICENSE): code and models are free to use, also in videos that earn money. Two parts come from others: the font [Inter](kit/font/LICENSE.txt) (SIL Open Font License) and [three.js](kit/web/THREE_LICENSE.txt) (MIT). All sounds and music were made by `kit/sound.py`.

The web pages speak 91 languages: the words are in `kit/web/words/CODE.json`. The flags are from [flag-icons](https://github.com/lipis/flag-icons) (MIT). A better translation is welcome.
