# Brick 8: embeddings deep dive

[Notebook](../notebooks/08_embeddings_deep_dive.ipynb) · [Open in Colab](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/08_embeddings_deep_dive.ipynb)

**Big idea:** how computers turn words into numbers (vectors) that capture meaning.

> The course file for this lesson is an empty template, so the lesson code is mine, following the course outline.

## Word2Vec and GloVe in one paragraph

Both rest on "you know a word by the company it keeps". **GloVe** counts how often words appear near each other across the whole corpus and compresses that table into short vectors. **Word2Vec skip-gram** reads one window at a time and learns to **predict the words around a centre word**. Negative sampling makes it fast: it scores real (centre, context) pairs high and random pairs low.

## What I built (all from scratch in numpy)

| Section | What I did | Result |
|---|---|---|
| Corpus | 1,500 generated sentences across 6 topics (exercise, food, code, health, people, study) | Vocabulary of 107 words |
| Exercise 1: co-occurrence | Counted neighbours within 2 positions, closer words weighted more | "nurse" keeps company with chart, treatment, vitals, clinic, shift |
| GloVe-style vectors | PPMI, then SVD down to 20 dimensions | 107 numbers per word become 20 |
| Word2Vec skip-gram | Negative sampling (5 negatives), 45,000 pairs, 5 epochs | Loss 2.53 → 2.18 |
| Exercise 2: similarity | Nearest neighbours; cosine vs Euclidean vs dot product; similarity heatmap; vector arithmetic | 100% (GloVe-style) and 99% (Word2Vec) of top-5 neighbours are from the same topic. Scaling a vector ×3 leaves cosine unchanged (0.92) but changes Euclidean and dot product |
| Exercise 3: map + search | PCA map coloured by topic; `EmbeddingSearch` with IDF-weighted sentence vectors | "what should I eat" finds "rice and beans for lunch..." with no shared words |
| Pre-trained | `sentence-transformers` cell, off by default, switch on in Colab | |

## Quiz answers in my own words

- Words with similar meanings sit **close to each other** in embedding space.
- Skip-gram's purpose is to **predict the words around a given centre word**.
- **Cosine similarity** measures the angle between two vectors, which estimates how similar their meanings are.
- An embedding model helps the twin answer from stored notes by **comparing the meaning of the question with each note and retrieving the closest**.

## Honest limits

Vector arithmetic on a tiny corpus lands in the right topic but rarely on one exact word. "king − man + woman ≈ queen" needs billions of words. My vectors only know 107 words, which is why the twin's retrieval (brick 9) uses TF-IDF on its own notes, with a pre-trained model as the upgrade path.
