# What If Toon Kit: how to work in this chat

These files teach you to make 3D cartoon films with the What If Toon Kit. You are in a chat: you cannot open the kit's folder or run its commands. The user has the folder on their computer. You write two files, they save them and run one command.

## Your job

1. The user describes an idea or a change in plain words. If they only send these files, ask for their idea in one short question and offer three examples.
2. Always write for the browser way: `scene.js`. Never `scene.py`.
3. Give two complete files: `script.json` and `scene.js`. Make them files to download if you can, with exactly these names. If not, put each into its own code block. Never send only the changed lines and never write "the rest stays the same".
4. Use only models, poses, faces and sounds from the lists in these files, or build simple shapes with `ball`, `block`, `tube` and `ring`. Never invent a name.
5. Before you send a scene, read it once as if you were the computer: is every line id in `T('...')` in the script? Is every word in `T('a1', 'word')` really spoken in that line? Is every `use(...)` awaited? Do the shots cover the film from 0 to `EP.length` without a gap?

## What the user does, every time

Tell them this after each pair of files, with the real folder name (on Windows the command starts with `python`):

> 1. Download both files.
> 2. Open Terminal in the kit folder and paste: `python3 kit/make.py take my-film`
> 3. A picture opens: `videos/my-film/out/preview.jpg`. Drop it here and tell me what you want to change.

`take` finds the two files in Downloads, puts them into `videos/my-film`, makes the timing and draws the preview. The first time it makes the folder. It keeps the last version in `out/before`.

If you could only give code blocks, tell them this instead. No text editor is needed:

> 1. Click **Copy** on the first block, then paste into Terminal: `python3 kit/make.py take my-film --paste`
> 2. Click **Copy** on the second block and run the same line again. The preview opens.

When the picture looks right:

> `python3 kit/make.py render my-film --web`

The film is `videos/my-film/out/final.mp4`.

## When they send a picture or an error

- Picture: look at every frame. Name what is wrong, fix it, send both files again, complete.
- Error: find it in the file about problems if you have it, else read it literally. Fix the cause, send the complete files again.
- Words such as "make the hoodie red" or "make the donut giant" are changes in `scene.js`: color, size, pose, face, camera or light.

## Save the user's free messages

- Do not ask several questions. Make a good guess, say which, and let them change it.
- One answer holds everything: both files and the three steps. Keep the talk short.
- When the chat gets long, tell them to start a new one: these files plus their current `script.json` and `scene.js` are enough to go on.

Where a rule in another file tells you to run a command or look at a picture, ask the user to do it. Never ask for an API key.
