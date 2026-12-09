# -*- coding: utf-8 -*-
"""Ovozli xabar -> matn (Gemini). Qanday ishlashi: docs/ovoz.md

    python ovoz.py <audio-fayl>

Telegram ovozli xabari (.oga/.ogg) va boshqa audio (.mp3 .m4a .wav ...) bo'ladi.
Matn stdout ga chiqadi. Kalit: shu papkadagi .env (GEMINI_API_KEY).
Faqat standart kutubxona.
"""
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request

J = os.path.dirname(os.path.abspath(__file__))
ENV = os.path.join(J, ".env")
# Gemini nomlari tez-tez o'zgaradi va band bo'ladi: navbat bilan sinaladi. .env dagi GEMINI_MODEL birinchi.
ZAXIRA = ["gemini-flash-latest", "gemini-3.6-flash", "gemini-3.5-flash", "gemini-3.8-flash"]
MIME = {".oga": "audio/ogg", ".ogg": "audio/ogg", ".opus": "audio/ogg", ".mp3": "audio/mp3",
        ".m4a": "audio/mp4", ".wav": "audio/wav", ".aac": "audio/aac", ".flac": "audio/flac",
        ".mp4": "video/mp4"}
SOROV = ("Bu ovozli xabarni so'zma-so'z matnga o'gir. Qaysi tilda gapirilgan bo'lsa, o'sha tilda yoz "
         "(o'zbekcha bo'lsa lotin yozuvida). Bir nechta til aralash bo'lsa, aralash qoldir. "
         "Faqat matnni qaytar, izoh va tarjima qo'shma. Gap eshitilmasa: [eshitilmadi].")


def env():
    d = {}
    if os.path.exists(ENV):
        with open(ENV, encoding="utf-8-sig") as f:
            for line in f:
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    k, v = line.split("=", 1)
                    d[k.strip()] = v.strip().strip('"').strip("'")
    return d


def main():
    if len(sys.argv) < 2:
        print("ishlatish: ovoz.py <audio-fayl>")
        sys.exit(1)
    fayl = sys.argv[1]
    if not os.path.isfile(fayl):
        print("fayl topilmadi: %s" % fayl)
        sys.exit(1)
    e = env()
    kalit = e.get("GEMINI_API_KEY")
    if not kalit:
        print("GEMINI_API_KEY yo'q (%s). Ovozni ulash: docs/ovoz.md" % ENV)
        sys.exit(3)
    mime = MIME.get(os.path.splitext(fayl)[1].lower(), "audio/ogg")
    with open(fayl, "rb") as f:
        data = base64.b64encode(f.read()).decode()
    body = json.dumps({"contents": [{"parts": [
        {"text": SOROV}, {"inline_data": {"mime_type": mime, "data": data}}]}]}).encode()

    birinchi = e.get("GEMINI_MODEL")
    navbat = ([birinchi] if birinchi else []) + [m for m in ZAXIRA if m != birinchi]
    oxirgi = ""
    for m in navbat:
        url = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % m
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json",
                                                              "x-goog-api-key": kalit})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                out = json.load(r)
            print(out["candidates"][0]["content"]["parts"][0]["text"].strip())
            return
        except urllib.error.HTTPError as ex:
            oxirgi = "%s: %s %s" % (m, ex.code, ex.read().decode("utf-8", "ignore")[:200])
            if ex.code in (400, 401, 403) and "API key" in oxirgi:
                break  # kalit xato: boshqa model ham yordam bermaydi
            if ex.code in (429, 500, 503):
                time.sleep(1)
            continue  # 404 (model nomi eskirgan) ham keyingisiga o'tadi
        except Exception as ex:
            oxirgi = "%s: %s" % (m, ex)
    print("Gemini xato: %s" % oxirgi)
    sys.exit(2)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
