# Brick 2: LLM anatomy, tokens and embeddings

[Notebook](../notebooks/02_llm_architecture_anatomy.ipynb) · [Open in Colab](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/02_llm_architecture_anatomy.ipynb)

**Big idea:** know the parts of an LLM and how they work together. Text becomes tokens, tokens become vectors, vectors get processed, and the output is a probability for every possible next token.

## What the notebook teaches

- **Tokenization:** split text into units and give each one an ID. Words outside the vocabulary become `<UNK>`.
- **Embeddings:** each token ID selects a vector. Words used in similar contexts end up with similar vectors (skip-gram training).
- **Pipeline:** tokenize → embed → contextual processing → output.
- **Digital twin encoder:** average my word vectors into one profile vector and compare profiles with cosine similarity.

## What I built

| Exercise | What I did | Result |
|---|---|---|
| 1.1 My tokens | Tokenized a short bio of me | 61 tokens, 49 unique. Top content words: ai, automation, nairobi, build |
| 1.2 Vocab size | Counted unknown tokens for vocab sizes 10 to 100, with a chart | Coverage goes from 44% to 75%, then stops: words never seen in training stay unknown at any size |
| 3.2 Mini language model | Bigram and trigram counts, with an embedding fallback for unseen contexts, plus generation and accuracy | "coffee is" → essential, "Python is my" → favorite. 90% on training sentences, 62% on new ones |
| 4.1 My profile | Rebuilt the vocabulary with my own text (unknown words went from 56 to 0), encoded my profile, compared it with 4 others, and filtered filler words out of interest detection | Closest: "Python AI builder". Interests: records, automation, tools, python, systems, ai |
| Challenge | 8 user profiles → embeddings → k-means clusters → "who should meet whom" → a small search engine → PCA plot | Search "patient records" → the two nurse profiles. Search "python ai" → Amina, then me |

**Something I noticed:** the course's simple trainer pulls every vector in the same direction, so all profiles looked about 99% alike (raw cosine never below 0.97). Subtracting the average profile (centering) removed that shared direction, and the clusters and recommendations started to make sense. Without that step the similarity numbers meant very little.

## My answers

1. **Why tokenize first:** a model only works with numbers. Token IDs select rows in the embedding table.
2. **What embeddings hold:** how a word is used. Similar contexts give nearby vectors.
3. **One-hot instead:** vectors as long as the vocabulary, mostly zeros, and every word equally far from every other. No notion of similarity.
4. **Sequence length:** in attention every token looks at every other token, so cost grows with the square of the length.
5. **After contextual processing:** an output layer scores every token, softmax gives probabilities, one token is picked, and the loop repeats.

## What this brick gives the twin

A profile text that a real LLM will tokenize and embed. In brick 5 my profile goes into the system instruction (see [twin/profile.json](../twin/profile.json)).
