# Brick 9: RAG 101, retrieval systems

[Notebook](../notebooks/09_rag_101_retrieval_systems.ipynb) · [Open in Colab](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/09_rag_101_retrieval_systems.ipynb)

**Big idea:** the pipeline is Load → Split → Embed → Retrieve → Answer. The twin looks things up in its notes instead of guessing.

> The course file for this lesson is an empty template, so the lesson code is mine, following the course outline.

## What I built

| Step | How | File |
|---|---|---|
| Load | Reads [twin/notes.md](../twin/notes.md) locally, or downloads it from this repo in Colab | `load_notes` |
| Split | One chunk per `##` section, long sections cut by sentence with overlap: 8 chunks | `split_notes` |
| Embed | TF-IDF (with a small stemmer so "running" matches "run") and LSA (TF-IDF compressed with SVD) | `TfidfEmbedder`, `LsaEmbedder` |
| Store + retrieve | `VectorStore` with cosine search; `ExpandingStore` adds synonyms to the question | |
| Answer | `RagTwin`: system instruction + retrieved notes + question, within a token budget, sent to Groq. Without a key it runs offline and shows the exact prompt | `RagTwin.ask` |
| Grounding | A similarity threshold (0.12) refuses before calling the model, and the system instruction says to answer only from the context | |

## Measuring retrieval

10 test questions, each with the section that should answer it:

| Retriever | hit@1 | hit@3 |
|---|---|---|
| TF-IDF | 80% | 90% |
| LSA (8 dimensions) | 80% | 80% |
| TF-IDF + query expansion | 100% | 100% |

The misses were vocabulary mismatches: "postgraduate programme" vs "Post Graduate Program", and "start a company" vs "co-founded". Query expansion fixed both, but I wrote those synonyms knowing the test questions, so the 100% flatters it. It's a patch; a pre-trained embedding model is the real fix.

## Two honest failures, and what they teach

- **"Where did Naomi study maths?"** was refused even though the answer is in the notes, because the notes say "Mathematics". Exact-word retrieval misses synonyms.
- **"Favourite football team"** got through the threshold on the word "team" and pulled the Rushlake section. The threshold alone isn't enough; the system instruction ("answer only from the context, otherwise say you don't know") is the second guard.

The threshold chart in the notebook shows the trade-off: raise it and fewer off-topic questions get through, but real questions start getting refused.

## What this brick gives the twin

[twin/digital_twin.py](../twin/digital_twin.py) now retrieves from [twin/notes.md](../twin/notes.md) on every question:

```bash
python twin/digital_twin.py --offline --ask "What is HatuaCare?"   # see the retrieved notes and the prompt
python twin/digital_twin.py --ask "What is HatuaCare?"             # real answer (needs GROQ_API_KEY)
```

Edit `notes.md` to change what the twin knows. It only knows what's written there.
