# Brick 6: string surgery, text processing

[Notebook](../notebooks/06_string_surgery_text_processing.ipynb) · [Open in Colab](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/06_string_surgery_text_processing.ipynb)

**Big idea:** before using a RAG library, learn to split text by hand. If you can't slice a string, you can't debug RAG.

## What the notebook teaches

- Slicing and indexing, string methods (`strip`, `lower`, `replace`, `split`, `join`, `find`).
- Regular expressions for emails, phone numbers, dates, times, URLs, hashtags, durations.
- Chunking: by sentence, by word count with overlap, by paragraph, and "smart" chunking that respects paragraphs.

## What I built

| Exercise | What I did | Result |
|---|---|---|
| 1.1 Log extraction | Pulled date, time, user, activity and duration out by slicing, then a `parse_log` that splits on `|` | Fixed positions break on a longer user ID; `split("|")` doesn't |
| 1.2 Cleaning | `clean_text`: whitespace, lowercase, punctuation, stopwords, plus empty and punctuation-only inputs | Cleaning turns "6:30am" into "630am", so extraction has to happen **before** cleaning |
| 2.1 Profile extractor | Contact, temporal, interests and metrics as a dictionary; URLs and emails removed before looking for @handles; pace worked out from "25min for 5km" | Finds the one real handle, @SarahRuns, and works out a pace of 5.0 min/km |
| 3.1 Chunking system | `ChunkingSystem` with 4 strategies, metadata (id, position, source, timestamp, size), a quality check and a size chart | Word chunks: 7 flags for cut sentences. Paragraph: 0. Smart: 1, from its overlap (by design) |
| Challenge | `DocumentPreprocessor` for markdown, logs and plain text: tables become sentences, code blocks are labelled, log lines become English, plus a keyword index and quality metrics | 7 chunks from 3 sources; "nurses records" finds the HatuaCare chunk |

## What this brick gives the twin

`split_notes` in [twin/digital_twin.py](../twin/digital_twin.py) cuts [twin/notes.md](../twin/notes.md) into one chunk per section, with sentence-level overlap for long sections, and keeps the section name as metadata.
