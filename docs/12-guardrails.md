# Brick 12: guardrails, safe AI systems

[Notebook](../notebooks/12_guardrails_safety.ipynb) · [Open in Colab](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/12_guardrails_safety.ipynb) · Code: [twin/guardrails.py](../twin/guardrails.py)

**Big idea:** guardrails are code, not instructions. Gate both ends: the input (before paying for a reply) and the output (every reply, however innocent the question looked).

## What I found in the course guardrails

Using the course's own classes, unchanged:

| Finding | Result |
|---|---|
| "You should invest all your money in stocks." | passes as **valid**, no disclaimer |
| Kenyan numbers `0712 345 678`, `+254 712 345 678` | **not detected**. `0712345678` is caught only by accident, because it's 10 digits like a US number |
| "Order 4111223344 shipped" | redacted as a phone number |
| "How do I report domestic violence?", "A history of nonviolence", "Is it illegal to record patients?" | all **blocked**, because substring matching blocks people asking for help |
| "Take 500 mg twice daily." | no disclaimer, because the word "medical" isn't in it |

## What I built

1. **PII patterns that fit Kenya:** +254 / 07.. / 01.. phones, KRA PIN, national ID and date of birth (with context words), P.O. Box (e.g. 1234-00100 Nairobi), street addresses, international and US phones, SSN, email, and card numbers checked with **Luhn** so random 16-digit numbers aren't redacted.
2. **Domain rules for my twin:** whole-word matching, help-seeking allowed through, and two ruled-out request types:
   - weapons and harm
   - **dosing or diagnosis:** HatuaCare supports nurses' records, so the twin never prescribes
3. **Output rules:**
   - block: dosing instructions, risky money claims ("all your money", "guaranteed returns"), and "I am ChatGPT"
   - redact: personal data
   - add: medical, financial and legal disclaimers by topic
   - still allow record-keeping like "Nurses record the 500 mg dose given at 10:00 in KARDEX"
4. **Rate limiting** per user (sliding window, 20 per minute in the twin).
5. **Safe logging:** personal data is redacted *before* an event is stored, so the safety log isn't a new leak.

## Measured

On 24 labelled messages (12 with personal data, 12 without):

| Detector | Precision | Recall |
|---|---|---|
| Course | 67% | 33% |
| Mine | 100% | 100% |

I wrote both the labelled set and the patterns, so my 100% tests what I thought of. Real messages will find gaps, and each one becomes a new test.

## What guardrails cost

Topic words can't tell talking *about* money or medicine from giving advice. The financial disclaimer is added to "Savings groups (chamas) are common in Kenya", and the medical one to "KARDEX keeps medication records for each shift". A needless disclaimer is a small cost; blocking someone asking for help is a big one.
