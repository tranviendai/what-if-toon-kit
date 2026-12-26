# When something goes wrong

Find the message, do the cure. For the AI: fix the cause and send complete files.

## In Terminal

| Message | Meaning | Cure |
|---|---|---|
| `can't open file 'kit/make.py'` | Terminal is not in the kit's folder | Type `cd` and a space, drag the folder into the window, press Enter |
| `command not found: python3` | Python is missing | Mac: `xcode-select --install`. Windows: `winget install Python.Python.3.13`, then open a new window and type `python` |
| `command not found: brew` | Homebrew is missing | Open https://brew.sh and paste its one line into Terminal |
| `The browser way needs Chrome or Edge` | No browser that can draw | Install Chrome |
| `No script.json or scene.js in Downloads` | The files were not downloaded, or went somewhere else | Download both again. Another folder: add `--from=~/Desktop` |
| `is not a complete script` or `is not a complete scene` | The answer was cut off | Say in the chat: "The file was cut off. Send the whole file again." |

## The browser page stopped

| Message | Cause in `scene.js` or `script.json` |
|---|---|
| `No line "a7" in script.json` | `T('a7')` points to a line that does not exist |
| a word is not found in a line | The word in `T('a1', 'word')` is spelled differently in the script. Commas and full stops do not matter |
| `has no part "lid"` | The message lists the real parts. Use one of them |
| `No pose` or `No face` | The message lists the real names |
| `is not a function` | Python names in a JavaScript scene: `speed_lines` is `speedLines` here, `pop_in` is `popIn` |
| `Cannot read properties of undefined` | A model was used before it arrived: write `await use(...)` |
| `Four lamps are the most.` | Take one `lamp` away |

## The picture is wrong

| What you see | Cure |
|---|---|
| Head cut off | Camera further back, or look higher. The hero is 1.7 m tall |
| Prop floats or sinks | Add the model's `low` value to its height |
| Empty picture | The camera looks the wrong way: characters look towards -Y, so the camera stands at negative Y |
| Everything tiny | Camera closer, or a longer lens: `lens: 45` |
| Cup is inside the hand | Move it a little with `hold(mug, robot, t0, t1, {at: [0, 0, -.07]})` |
| Too dark after `light()` | Brighter `lit` and `shade` numbers |
| Caption covers a face | `captions(words('a1'), {y: -.8})`, or move the camera |

## The free plan

- **"You have reached your limit":** wait for the time Claude shows. Your chat and your files stay.
- **The chat forgets things or gets slow:** start a new chat with these files and your newest `script.json` and `scene.js`.
- **Tired of adding the files each time:** make a project on [claude.ai](https://claude.ai/projects) and put them there once.
