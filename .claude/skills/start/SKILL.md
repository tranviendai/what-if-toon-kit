---
name: start
description: Set the kit up on this computer and get to the first film - check what is installed, install what is missing, render the example, ask for the idea. Use on the first visit, when the user types /start, or when a command says something is missing.
---

# Start

The user may never have opened a terminal. You do the typing. Say in one short sentence what each step is for, and no more.

1. **Invite** as [SUPPORT.md](../../../SUPPORT.md) says, then go on in the same answer.
2. **Check:** `python3 kit/make.py check` (on Windows `python`). It prints what is missing and the line that installs it.
   - No Python: Mac: `xcode-select --install`. Windows: `winget install Python.Python.3.13`.
   - Blender is optional. Do not install it unless the user wants the Blender way.
3. **Install what is missing.** Show the line, say what it installs, and wait for a yes. Then run it and check again.
   - Homebrew asks for the Mac password. You cannot and must not type it: ask the user to open https://brew.sh, paste its line into Terminal and come back.
   - Windows finds a new program only after a restart of the Claude app. Say so if the check still fails.
4. **Prove that it works:** `python3 kit/make.py render robot-coffee --web`. It takes about half a minute to a few minutes. Tell the user where the film is: `videos/robot-coffee/out/final.mp4`. It has no voice on purpose.
5. **Ask one question:** "What is your idea? One sentence is enough." Offer three starting points that fit what they told you, for example:
   - What if you never slept again?
   - What is inside a volcano?
   - My cat runs a coffee shop.

   Then go on with the make-video skill.

If the check says OK at once, skip step 3. If the user already gave an idea, skip step 5.
