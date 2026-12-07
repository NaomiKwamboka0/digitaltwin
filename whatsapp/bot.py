"""
Naomi's digital twin on WhatsApp (Week 4, brick 17), via the Twilio WhatsApp API.

Differences from the course bot, each one fixing something found by testing it:
- every request must carry a valid X-Twilio-Signature, or it's rejected (403)
- no debug=True (Flask's debugger lets anyone who can reach it run code)
- no hard-coded fallback secret; the app refuses to start without TWILIO_AUTH_TOKEN
- one twin per person, expired after 24 hours idle, capped in number
- phone numbers are hashed before they're stored or logged
- replies over Twilio's 1,600-character limit are split
- photos and voice notes get a polite "text only for now", not a crash

Environment:
  TWILIO_AUTH_TOKEN    required, from the Twilio Console
  GROQ_API_KEY         optional; without it the twin answers offline from notes and tools
  PUBLIC_WEBHOOK_URL   the exact https URL set in Twilio (behind proxies, request.url can be wrong)
Run:   gunicorn whatsapp.bot:app   (production)   or   python -m whatsapp.bot   (local)
"""
from __future__ import annotations

import hashlib
import logging
import os
import sys
import time
from pathlib import Path

from flask import Flask, Response, abort, request
from twilio.request_validator import RequestValidator
from twilio.twiml.messaging_response import MessagingResponse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "twin"))
import channels  # noqa: E402

log = logging.getLogger("twin.whatsapp")
SESSION_TTL = 24 * 3600        # forget a conversation after a day of silence
MAX_SESSIONS = 500             # memory cap on a small free server


def user_id(phone: str) -> str:
    """A stable, non-reversible id for a phone number, so logs and memory never hold the number."""
    salt = os.environ.get("USER_ID_SALT", "digitaltwin")
    return hashlib.sha256((salt + phone).encode()).hexdigest()[:12]


def create_app(auth_token: str | None = None, groq_key: str | None = None, public_url: str | None = None,
               validate: bool = True, clock=time.time) -> Flask:
    auth_token = auth_token or os.environ.get("TWILIO_AUTH_TOKEN")
    if validate and not auth_token:
        raise RuntimeError("TWILIO_AUTH_TOKEN is not set. Refusing to start an unauthenticated webhook.")
    validator = RequestValidator(auth_token) if validate else None
    groq_key = groq_key if groq_key is not None else channels.get_api_key()
    public_url = public_url or os.environ.get("PUBLIC_WEBHOOK_URL")
    sessions: dict[str, channels.ChatSession] = {}

    app = Flask(__name__)
    app.config["SESSIONS"] = sessions

    def get_session(uid: str) -> channels.ChatSession:
        now = clock()
        for k in [k for k, s in sessions.items() if now - s.last_active > SESSION_TTL]:
            del sessions[k]
        if uid not in sessions:
            if len(sessions) >= MAX_SESSIONS:
                oldest = min(sessions, key=lambda k: sessions[k].last_active)
                del sessions[oldest]
            sessions[uid] = channels.ChatSession(groq_key, user=uid, rate_limit=10)
        sessions[uid].last_active = now
        return sessions[uid]

    @app.get("/")
    def health():
        return {"status": "ok", "sessions": len(sessions)}

    @app.post("/webhook")
    def webhook():
        if validator:
            url = public_url or request.url
            if not validator.validate(url, request.form.to_dict(), request.headers.get("X-Twilio-Signature", "")):
                log.warning("rejected a request with a missing or invalid Twilio signature")
                abort(403)
        sender = request.form.get("From", "")
        body = request.form.get("Body", "").strip()
        num_media = int(request.form.get("NumMedia", "0") or 0)
        uid = user_id(sender)
        session = get_session(uid)
        lang = channels.detect_language(body)

        if num_media and not body:
            reply = channels.TEXT[lang]["media"]
        else:
            reply = session.reply(body)
        log.info("user %s: %d chars in, %d chars out", uid, len(body), len(reply))

        twiml = MessagingResponse()
        for part in channels.split_for_whatsapp(reply):
            twiml.message(part)
        return Response(str(twiml), mimetype="application/xml")

    return app


if os.environ.get("TWILIO_AUTH_TOKEN"):      # gunicorn whatsapp.bot:app
    app = create_app()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    create_app().run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))   # never debug=True
