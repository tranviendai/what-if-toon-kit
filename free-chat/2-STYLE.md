# Style rules

## 1. Pick one of five styles

Use the style the user names. If they name none, take the best fit and say which one, or offer a choice.

| Style | Good for | Look | How to build it here |
|---|---|---|---|
| **Deep Dive 3D** | "What happens if...", science, the human body | Soft studio light, dark or deep blue background with depth, objects clearly apart | `sky('studio')` or `sky('deep')`, one large model, slow orbit |
| **Night File 3D** | Mystery, true crime, strange events | Dark, high contrast, a spotlight on the subject | `sky('night')`, blue `tint`, close shots, few props |
| **Inside Out** | How something works inside, anatomy | Flat cutaway like an X-ray, clear outlines, contrasting layers | flat layers one in front of the other, camera straight from the front: `videos/inside-volcano` |
| **Stick Story** | Survival, "What would you do...", everyday comedy | Simple character with strong expressions, quiet background, action first | `hero` and one place |
| **Paper Atlas** | History, geography, world events | Layered cut paper, soft shadows, maps and travel lines | `sky('paper')`, thin blocks in layers, `arrow`: `videos/paper-map` |

Keep one style for the whole video.

## 2. Movement and camera

- One shot is one idea and lasts 1.5 to 3 seconds. No picture stands still for more than 2 seconds.
- The camera always does something: zoom in on what is being said, zoom out for the overview, slide along with the action.
- Movements start and stop softly. No jerks.
- Change shots with a whip pan, a zoom through an object, or a hard cut exactly on a word or a sound.
- Characters act: they grab, look, react, fall. Never let them just stand and sway.
- Hands and feet touch things. They do not pass through them.

## 3. Effects

- Give every scene at least one visual aid: speed lines, dust, debris, a light camera shake at the peak, an arrow, a focus ring, a bar that fills, or a running number.
- Cut an object open when you explain what happens inside it.
- An effect needs a reason. Two at the peak are strong, five are noise.

## 4. Captions

- In the lower third, clear of the subject. In a tall film they move up by themselves: apps draw their buttons over the lowest fifth and the right edge.
- ALL CAPS, heavy letters without serifs, dark edge.
- Two to four words at a time, in time with the voice.
- Colour only the key word: yellow as the normal choice, bright blue for facts, red for danger (not in front of fire or lava, yellow is easier to read there).
- Never hide a face or the thing the line is about.

## 5. Sound

- The voice is in front. Effects sit clearly below it, music far below. `make.py` sets these levels.
- Calm and soft. No sharp or sudden loud sounds.
- Every important movement gets one sound that fits it.

## 6. Story

- The first two seconds show the problem or the surprise. No greeting, no logo.
- Short sentences. Each line gives a new fact, a new picture or a joke.
- A long video ends with one friendly request to like and subscribe.
