---
name: add-voice
description: Add a voice to a video - the user's own recording, any voice tool, or ElevenLabs - and move the scene to the new timing. Use for voice, narration, recording, ElevenLabs or a new language.
---

# Add a voice

The scene follows `voice/timing.json`, so finish the words before you record. After every voice change: `preview`, then `render`.

## A. Own recordings or any other voice tool

1. Give the user the lines from `script.json` with their ids.
2. They save one file per line in `videos/NAME/voice/`: `a1.wav`, `a2.mp3`, `a3.m4a` and so on.
3. Run `python3 kit/make.py voice NAME`.

The kit measures each file and estimates when each word is spoken. If a picture comes too early or too late, split the line into two shorter ones.

## B. ElevenLabs

1. The user copies `.env.example` to `.env` and puts the key in. Do not ask for the key, do not open `.env`, and tell the user not to paste it into the chat.
2. The user picks a voice on elevenlabs.io and gives you its voice id. Put it into `script.json` as `voice_id`. `voice_model` is already set and can be changed.
3. Run `python3 kit/make.py voice NAME --eleven`. It only shows how many characters it would send.
4. Tell the user that number and wait for a clear yes.
5. Run it again with `--yes`.

Finished lines are kept in `voice/eleven/`. Only changed lines are made again. Here the time of each word is exact.

## C. No voice yet

`python3 kit/make.py voice NAME --draft` guesses the timing from the text. Good for building the scene.

## Another language

Copy the video folder, translate the lines so they sound natural when spoken, and change the words inside `T(...)` and `hot` to the new language. Then add the voice.

## Check

- Does the last word end before `length`? The command tells you.
- Listen to the whole film once: names, numbers, odd pauses.
- Use only voices you are allowed to use. Do not copy a real person's voice without their permission.
