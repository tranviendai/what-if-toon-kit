---
name: review-film
description: Look at a rendered film with the eyes of a stranger and fix what is wrong - still pictures, cut off heads, unreadable captions, a weak start. Use after every render, or when the user says a film is boring, slow, ugly or looks wrong.
argument-hint: "[video name]"
---

# Review a film

1. `python3 kit/make.py look NAME`. It measures what a program can measure and makes `out/look.jpg`.
2. Open `out/look.jpg` and look at every picture. For each one ask:
   - Can I say in one second what happens here?
   - Is a head, a hand or a caption cut off or covered?
   - Does anything float, sink into the floor or go through something else?
   - Is it the same picture as the one before?
3. Check a doubtful moment closely: `python3 kit/make.py preview NAME 3.1,3.2,3.3,3.4 --web`.
4. Look at the first picture alone. Would you stop scrolling for it?
5. Write down at most five faults, the worst first, with the second and the cause. Fix them in the scene, not in `kit/`.
6. Preview the fixed moments, render, and look again. Two rounds are normal. Stop when the rest is taste and tell the user what is left.

## Common cures

| What you see | Cure |
|---|---|
| Slow in the middle | cut a line, or split the shot in two with a new camera side |
| "Nothing moves" | give the character a reaction, let the camera push in, add one moving thing in the back |
| The joke does not land | half a second of silence before it, a close face after it |
| Looks flat | `light()` with a low sun, something near the camera, something far away |
| Captions hard to read | fewer words at a time (`per: 2`), a calmer background behind them |
| Everything is the same size | make one thing in the picture much bigger than is reasonable |

You cannot hear the film. Say so, and ask the user to listen once for names, numbers and odd pauses.
