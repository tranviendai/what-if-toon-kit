# What If Toon Kit

Make 3D cartoon videos by talking to Claude. You describe the idea in one sentence. Claude writes the lines, builds the scene, checks its own pictures and makes the film on your computer.

![Four example films](docs/steps/films.webp)

- **More than 190 models** to use and change: characters, places and props. [Turn them in 3D](https://jzeno.online/toonkit/) or read [MODELS.md](MODELS.md).
- **Six skills for Claude Code**: setup, planning, making, modelling, voice and review.
- **Four example films** to learn from: a joke, a campfire with real light, an explainer, and a tall film for phones.
- **Captions, camera, effects, sounds and music**, all timed to the spoken words.
- **Two ways to draw the same film**: your browser (fast) or Blender.

**[The guide with real pictures of every step](https://jzeno.online/toonkit/guide)**, in 91 languages.

## Which Claude plan?

| | **Pro, Max or higher: recommended** | Free |
|---|---|---|
| Works with | Claude Code: it opens this folder and works in it | the normal Claude chat |
| Setup | type `/start`, Claude installs what is missing | you type three lines into Terminal |
| Your part | the idea, and saying what to change | the same, plus saving files and sending pictures back |
| Give it the kit | open this folder | add the files in [free-chat](free-chat/HOW-TO-USE.md) |
| Speed | one sentence, then watch | several rounds, limited messages |

Claude Code needs a [paid plan](https://claude.com/pricing). The kit itself is free either way.

# With Claude Code (Pro and higher)

### 1. Download

Click the green **Code** button on [GitHub](https://github.com/tranviendai/what-if-toon-kit), then **Download ZIP**. Unzip it and put the folder on your Desktop.

![Code, then Download ZIP](docs/steps/github.webp)

### 2. Open it in Claude

Install the [Claude app](https://claude.com/download), open it and click **Code**. Choose **Local**, then **Open folder…**, and pick `what-if-toon-kit-main`. Claude asks if you trust the folder: this kit brings its own skills and a short list of its own commands that run without asking ([see the list](.claude/settings.json)).

Do you like the terminal more? Type `claude` inside the folder.

### 3. Type `/start`

Claude checks your computer, asks before it installs something, and makes the example film as a test.

![A real first conversation](docs/steps/start.webp)

### 4. Type your idea

> Make a 30 second video: What if you never slept again? Use the hero, the bedroom and the ghost.

![From one sentence to a preview](docs/steps/idea.webp)

### 5. Change it by talking

> Make the ghost angrier and zoom in on the clock.

![Before and after one sentence](docs/steps/change.webp)

Then add your voice (below) and say: *My voice is ready. Make the film.*

### The skills

Claude picks the right one by itself. You can also type its name.

| Type | What it does |
|---|---|
| `/start` | checks the computer, installs what is missing, makes the example |
| `/plan-video` | hook, lines and a shot list before anything is built |
| `/make-video` | the scene, the preview, the film, long films in blocks |
| `/make-model` | a new character, place or prop from your words or a picture |
| `/add-voice` | your recordings, ElevenLabs, another language |
| `/review-film` | looks at the finished film like a stranger and fixes the worst faults |

### Prompts that work well

- *Plan three hooks for: why do cats knock things off tables? Pick the best one and make it.*
- *Make it tall for phones, 25 seconds.*
- *Make a model of a rubber duck with sunglasses and put it on the table.*
- *The middle is slow. Review the film and fix the three worst seconds.*
- *Make the same film in Spanish.*

# With the free Claude chat ($0)

The chat cannot open a folder, so you give it the kit as files. [free-chat/HOW-TO-USE.md](free-chat/HOW-TO-USE.md) explains it on one page:

1. Install [Chrome](https://www.google.com/chrome/) and FFmpeg. Mac with [Homebrew](https://brew.sh): `brew install ffmpeg`. Windows: `winget install Gyan.FFmpeg Python.Python.3.13`
2. Open Terminal in this folder: `python3 kit/make.py check`
3. Drag files 1 to 6 from `free-chat` into a [new chat](https://claude.ai/new) and type your idea.
4. Download the two files Claude gives you and paste one line. It puts them in place and opens a preview:

```bash
python3 kit/make.py take my-film
```

5. Drop the preview into the chat and say what to change. When you like it: `python3 kit/make.py render my-film --web`

![The files in a new chat](docs/steps/chat.webp)

# Good to know for both

## Browser way or Blender way

| | Browser way | Blender way |
|---|---|---|
| You need | Chrome or Edge, and [FFmpeg](https://ffmpeg.org/download.html) | [Blender 5](https://www.blender.org/download/) and FFmpeg |
| The pictures are in | `scene.js` (Three.js, already included) | `scene.py` |
| Look at it live | `python3 kit/make.py web robot-coffee` | `python3 kit/make.py open robot-coffee` |
| Make the film | `python3 kit/make.py render robot-coffee --web` | `python3 kit/make.py render robot-coffee` |
| Time for the 23 s example on our test Mac | under a minute | about 5 to 6 minutes |

Both use the same script, voice, models and sounds. Not sure? Take the browser way.

**Other AIs** (Codex, Cursor, Gemini CLI and so on): most of them read `AGENTS.md`. If yours does not, start with "Read AGENTS.md first."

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
free-chat/  the kit as files for the free Claude chat
models/     the models, with small pictures
examples/   models made with code: a donut, a well with a bucket, a new character from the hero
kit/        the engine: make.py runs everything
index.html, guide.html   the 3D model page and the step-by-step guide
rules/      how a good video looks
.claude/skills/   the six skills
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
