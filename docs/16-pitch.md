# Brick 16: the pitch

[Notebook](../notebooks/16_pitching_storytelling.ipynb) · [Open in Colab](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/16_pitching_storytelling.ipynb) · **The pitch itself: [docs/pitch.md](pitch.md)**

**Big idea:** Problem, Solution, Impact. No jargon.

## What I found in the course code

- **The Q&A cell crashes** (SyntaxError): two-line answers inside a dict without brackets.
- **PitchBuilder's "2-minute pitch" comes out at 0.9 minutes,** and it counts the `=== PROBLEM (30s) ===` headers as spoken words (131 counted, 119 spoken).
- **Its fixed sentence frames break grammar:** "It works by farmers snap a photo and get instant diagnosis".
- **Its example numbers are invented,** and nothing checks them.

## What I built

A **pitch checker** that reads [pitch.md](pitch.md) and reports:

- timing per section at 140 words a minute, without counting headers
- jargon
- every number in the pitch, each of which must match a real result in this repo
- the blanks still to fill

| | Mine | Course example |
|---|---|---|
| Length | 284 words, about 122 s (target 120) | 119 words, about 51 s |
| Jargon | none | none |
| Numbers without a source | none | 11 |
| Blanks to fill | `[__ people]`, `[__ feedback]` | none (traction was invented) |

**Exercises:**

- **PSI script:** in [pitch.md](pitch.md).
- **User story:** a true one from testing, the Kiswahili question that failed and then worked. 127 words, about 54 s.
- **Demo script:** 8 steps, 0:00 to about 2:00, each one something the app tests confirm it does.
- **Recording:** for me to do, with the feedback form.
- **Q&A prep:** 10 questions with honest answers, including what still gets through.

**One correction I made to my own pitch:** the "11 of 19 leaked" and "0 of 19 leaked" results come from a test model built to obey every attack, not from Llama on Groq. The pitch now says so, and has a blank for the live red-team result once it runs with a key.
