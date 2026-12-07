# Brick 17: the twin on WhatsApp

[Notebook](../notebooks/17_mobile_reality_whatsapp.ipynb) · [Open in Colab](https://colab.research.google.com/github/NaomiKwamboka0/digitaltwin/blob/main/notebooks/17_mobile_reality_whatsapp.ipynb) · Code: [whatsapp/bot.py](../whatsapp/bot.py), [render.yaml](../render.yaml)

**Big idea:** prototype on the web, reach real users on WhatsApp.

## What I found in the course bot

I posted messages to the course's "Intelligent Bot" with Flask's test client, exactly as Twilio would:

| Message | Course bot replied | Why |
|---|---|---|
| "What is this?" | "Hello there!" | `"hi" in "this"` is True |
| "My name is Naomi" | "Nice to meet you, My name is Naomi!" | it checks lowercase but splits the original text |
| "Which shift is next?" | "Hello My name is Naomi!" | "shift" contains "hi", plus the broken name |
| A POST with no Twilio signature | HTTP 200 | it never checks `X-Twilio-Signature`: anyone can send fake messages |

It also runs `debug=True` (Flask's debugger lets whoever reaches it run code), hard-codes a fallback secret key, and downloads media with no timeout or size limit.

**Corrections from Twilio's docs:** the Sandbox expires **3 days after joining**, not "24 hours of inactivity" ([Sandbox docs](https://www.twilio.com/docs/whatsapp/sandbox)). Separately, WhatsApp only allows free-form replies within 24 hours of the user's last message.

## What I built

[whatsapp/bot.py](../whatsapp/bot.py) puts the same twin as the web app behind a Twilio webhook:

- **signed requests only:** unsigned, forged, or signed for a different URL all get 403
- **no `debug=True`,** and no fallback secret: the bot refuses to start without `TWILIO_AUTH_TOKEN`
- **one twin per person,** so to-do lists and memory don't mix, forgotten after 24 hours idle and capped at 500 sessions
- **phone numbers hashed** before they're stored or logged
- **long replies split** under Twilio's 1,600-character limit
- **photos and voice notes** get "text only for now"
- **menu numbers, `help`/`msaada`, `reset`,** Kiswahili greetings and questions

**A bug the notebook caught:** the 24-hour expiry test still showed yesterday's task. Each reply was resetting the session's clock to real time, overriding the bot's own clock. It worked in production only by coincidence. It's fixed, and it's now a test.

## Deploying (free, with a catch)

[render.yaml](../render.yaml) deploys the bot as a free Render web service running `gunicorn whatsapp.bot:app`.

**The catch:**
- Render's free tier sleeps after 15 minutes without traffic ([docs](https://render.com/docs/free)), and waking takes tens of seconds.
- Twilio waits at most 15 seconds for a reply, so the first message after a quiet spell can fail.
- The fix is a free pinger (e.g. cron-job.org) calling the health URL every 10 minutes, or a paid instance.

Step-by-step setup (Render, then the Twilio Sandbox webhook, then joining from your phone) is in the notebook's Exercise 4.

## Tests

The bot's behaviour is covered in [tests/test_channels.py](../tests/test_channels.py):

- signatures
- users kept apart
- hashed ids
- media
- 24-hour expiry
- refusing to start without a token

Together with the Week 3 tests, that's **94 tests**.
