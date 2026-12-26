---
name: plan-video
description: Turn an idea into a hook, spoken lines and a shot list before any scene is built. Use at the start of every new video longer than 20 seconds, when the user asks for ideas, a script, a hook or a storyboard, or when a film feels slow.
argument-hint: "[idea]"
---

# Plan a video

Ten minutes of planning save an hour of rendering. Write the plan into `videos/NAME/PLAN.md` and show the user the short version: the question, the first line, the peak, the ending. Then build. Wait for an answer only if they asked to approve the plan.

## 1. The question

One film answers one question that a stranger would ask. Write it in ten words or less. Then write the answer in one sentence. If the answer is boring, change the question.

## 2. The first two seconds

Write three openings of different kinds and keep the strongest:

- **Already in trouble:** "I have been awake for eleven days."
- **A fact that sounds wrong:** "Your stomach gets a new lining every few days."
- **A picture that needs an explanation:** a robot drinks your coffee and looks at you.

The picture of second 0 must work without sound. No greeting, no title card.

## 3. The lines

- One line, one thought, about 3 to 12 words. Read it aloud: if you run out of breath, cut it.
- About 2.5 words are spoken in a second. A 40 second film has about 90 words.
- Each line adds a fact, a turn or a joke. Delete lines that only repeat the picture.
- Raise the stakes in steps: small, bigger, too much, consequence.
- The last line answers the question or turns it around.

Check facts in a science or history film and keep the links in `SOURCES.md`.

## 4. The shot list

One row per shot, about one every 2 seconds:

| Line | Word it starts on | What we see | Who does what | Camera | Sound |
|---|---|---|---|---|---|
| a1 | (start) | cafe, morning | hero waits, taps the table | wide, slow push in | |
| a2 | robot | robot slides in | puts the cup down | low, from the left | ding |

Then check the list:

- Does the camera distance change from row to row? Wide, middle, close, never three the same.
- Does every character do something in every row?
- Is there one shot nobody expects? Put it at the peak.
- Is every model in `MODELS.md`? Mark the ones to build.

## 5. A film for phones

`python3 kit/make.py new "Title" --tall`. Keep faces and captions in the middle: apps put their buttons over the right edge and the lowest fifth. Tall pictures are narrow, so stack things in depth instead of side by side and stand closer.
