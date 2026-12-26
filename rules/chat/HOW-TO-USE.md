# The kit for the free Claude chat

This page is for you. The other files are for Claude.

On the free plan Claude cannot open a folder on your computer, so you give it these files instead. You save what it writes and run one line. It costs nothing, it is slower, and the number of messages is limited. With a paid plan Claude Code does the saving, the drawing and the checking by itself: see the [README](../README.md).

## What to add

| Add to the chat | Files |
|---|---|
| **Always** | `1-START.md` to `6-EXAMPLE-STORY.md` |
| For light, shadows and hands | `7-EXAMPLE-LIGHT.md` |
| To explain how something works | `8-EXAMPLE-EXPLAINER.md` |
| For Shorts, Reels and TikTok | `9-EXAMPLE-PHONE.md` |
| When something goes wrong | `10-PROBLEMS.md` |

## How

1. Open a [new chat](https://claude.ai/new), click **+** and then **Add files or photos**. Open this folder, pick the files and click **Open**. Or drag them into the chat.
2. Type your idea: *Make a 30 second film: What if you never slept again?*
3. Download the two files Claude gives you: `script.json` and `scene.js`.
4. Open Terminal in the kit's folder and paste this line. On Windows type `python` instead of `python3`.

```bash
python3 kit/make.py take my-film
```

   Claude shows code blocks instead of files? Click **Copy** on the first block and run `python3 kit/make.py take my-film --paste`. Then do the same with the second block.

5. A picture with small frames opens. Drop it into the chat and say what you want to change. Repeat 3 to 5.
6. Make the film:

```bash
python3 kit/make.py render my-film --web
```

## Add the files only once

Free accounts can have up to five projects. Open [claude.ai/projects](https://claude.ai/projects), make a project called "My films" and add the files there. Each new chat in it already knows the kit.

`drop-into-claude.txt` in the main folder is files 1 to 7 in one piece, if you prefer a single file.
