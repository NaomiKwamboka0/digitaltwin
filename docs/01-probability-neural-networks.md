# Brick 1: probability and neural networks

[Notebook](../notebooks/01_probability_neural_networks.ipynb) · [Open in Colab](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/01_probability_neural_networks.ipynb)

**Big idea:** AI isn't thinking, it's predicting the next number. The twin's first skill is guessing what I'll do next from what I've done before.

## What the notebook teaches

- **Probability:** count how often each activity happens and divide by the total.
- **Conditional probability:** P(next | current). What comes after "Work" is different from what happens on an average day. This is a Markov chain.
- **Perceptron:** inputs × weights + bias, squashed by a sigmoid into a probability.
- **Neural network:** a hidden layer and backpropagation, so the weights learn from data.
- **Link to LLMs:** an LLM does the same thing with words. It scores every possible next token and picks one.

## What I built

| Exercise | What I did | Result |
|---|---|---|
| 1.1 My routine | Two weeks of my days (sample pattern), probabilities and a chart, plus a test of how more data shrinks the error | Work 57%. Error vs the "true" routine falls from 0.043 (14 days) to 0.005 (1,400 days) |
| 1.2 Markov prediction | Finished `predict_next_activity`, added greedy and sampled 5-step sequences | Greedy gets stuck in a loop, sampling gives varied days, the same choice LLMs make with temperature |
| 2.1 Features | Ran the three test cases and broke down each feature's contribution | Low sleep 90.6%, more free time 98.5%, low energy 94.3%. Energy has the biggest weight but sleep contributes the most because of its scale |
| 2.2 Scenarios | Tested the trained network on three situations | Weekend evening 73%, weekday morning 6%, edge-case weekend 23% |
| 2.3 Improve the twin | Realistic data generator, 3 hidden sizes, 3 learning rates, a two-hidden-layer network, accuracy chart | All land at 70–72% vs 60.5% for guessing. The noise in the data sets the ceiling, not the network |
| Challenge | Simulated 8 weeks in 4 blocks a day, compared three predictors, plotted what the twin learned | Most common 34%, Markov 48%, softmax with day + time 66%. Time features help a lot |

## My answers

1. **Words vs activities:** both look at what came before and pick the next item from a fixed set, 5 activities or a vocabulary of thousands of tokens.
2. **Role of probability:** the model never knows the answer. It gives every option a probability, then takes the top one or samples.
3. **Unexpected words:** sampling can pick a less likely word, and thin or misleading training data can make the "most likely" word wrong.
4. **Context:** P(next | Work) is very different from P(next). More context narrows the options, which is what attention does for LLMs.

## What this brick gives the twin

A summary of my routine as probabilities (`routine_summary` in [twin/digital_twin.py](../twin/digital_twin.py)), which goes into the twin's system instruction in brick 5.
