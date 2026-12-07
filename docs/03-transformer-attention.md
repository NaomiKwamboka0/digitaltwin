# Brick 3: the transformer and attention

[Notebook](../notebooks/03_transformer_attention.ipynb) · [Open in Colab](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/03_transformer_attention.ipynb)

**Big idea:** attention is how the model uses context. "Bank" means money next to "deposit" and riverside next to "river".

## How self-attention works

1. Each word's embedding is multiplied by three learned matrices to get a **query** (what I'm looking for), a **key** (what I offer for matching) and a **value** (the content I pass along).
2. Each query is compared with every key using a dot product, divided by √d to keep the numbers stable.
3. **Softmax** turns those scores into weights between 0 and 1 that add up to 1.
4. The output for each word is the weighted sum of the values. Words that matter more contribute more.

## What I built

| Section | What I did | Result |
|---|---|---|
| Exercise 1.1 | Finished `visualize_attention` and plotted the heatmap for "I love my digital twin" | Rows sum to 1. With untrained weights the pattern is close to even, since training is what makes it sharp |
| Bank problem (extra) | Hand-made embeddings with money and nature dimensions, then attention over each of the 3 sentences | "bank" attends to deposit/money in sentence 1 (reads as MONEY) and to river or steep/grassy in sentences 2 and 3 (reads as NATURE) |
| Causal mask + multi-head (extra) | `MultiHeadAttention` with 2 heads and a mask that hides future words | Upper triangle of each map is zero, and output shape equals input shape so blocks can be stacked |

The original notebook stops after Exercise 1.1, so I added the bank demo and the multi-head section to cover the rest of the lesson and the quiz.

## Quiz points in my own words

- The three concepts in self-attention are **query, key and value**.
- A **query** is compared against keys to decide where a word looks.
- After **softmax**, scores become weights that sum to 1.
- **Multiple heads** specialise: syntax, coreference, topic.

## What this brick gives the twin

When the twin reads a long conversation, attention lets it focus on the parts that matter for the current question. In brick 5 that works because the whole history is sent with each prompt.
