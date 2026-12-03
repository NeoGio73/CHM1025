# Recording a chapter's narration (for Claude Code on Omen)

The chapter pages play recorded narration when it exists and fall back to the
device's built-in voice when it does not. The recordings are made with Fish Audio:

- Slides and the professor's lines: the instructor's own trained voice, **Wise Professor**
  (one of the account's own voices).
- The student's lines in the Listen conversation: the licensed Fish Audio library voice
  **Luminous Expressive Female**.

## One-time setup (the instructor does this, not Claude)

The Fish Audio API key must be in the `FISH_API_KEY` environment variable. If it is not
set yet, create a key on fish.audio (account menu, API Keys) and, in a Windows terminal, run
`setx FISH_API_KEY "the-key"`, then open a new terminal. Claude should never ask for the key,
print it, or write it into any file.

## Steps

From the root of the CHM1025 repository:

1. `git pull`
2. Check that the key is present without showing it:
   `python -c "import os; print('key set' if os.environ.get('FISH_API_KEY') else 'key missing')"`
   If it is missing, stop and ask the instructor to do the one-time setup.
3. `python open-text/narrate.py ch07-chemical-quantities`
   (records only clips that are new or whose text changed; about 31 clips the first time)
4. `python open-text/ch07-chemical-quantities/source/build.py`
   (it should report "recorded narration: 31 of 31 clips")
5. `python open-text/build_book.py`
6. Let the instructor listen to two or three clips in `open-text/ch07-chemical-quantities/audio/`
   (for example `s01.mp3`, `d01.mp3`, `d02.mp3`) before committing. If a word is mispronounced,
   change the wording in the chapter's `source/content.json` and run steps 3 to 5 again.
7. Commit with the instructor's usual name and email for this repository, and push.

For another chapter, use its folder name in step 3 and its own `source/build.py` in step 4.
