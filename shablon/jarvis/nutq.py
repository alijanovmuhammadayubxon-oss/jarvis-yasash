# -*- coding: utf-8 -*-
"""Matn -> ovoz (Gemini TTS). Qanday ishlashi: docs/ovoz.md

    python nutq.py "<matn>" [chiqish-fayl]

Chiqadi: .ogg (Telegram ovozli xabari formati) fayl yo'li. ffmpeg bo'lmasa .wav.
Kalit: shu papkadagi .env (GEMINI_API_KEY, ixtiyoriy GEMINI_TTS_VOICE).
Fayllar tmp/ papkaga tushadi, 2 kundan eskilari o'zi tozalanadi.
"""
import base64
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave

J = os.path.dirname(os.path.abspath(__file__))
ENV = os.path.join(J, ".env")
TMP = os.path.join(J, "tmp")
MODELLAR = ["gemini-2.5-flash-preview-tts", "gemini-3.1-flash-tts-preview", "gemini-2.5-pro-preview-tts"]
OVOZ = "Kore"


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


def ffmpeg():
    ichki = os.path.join(J, "ffmpeg", "ffmpeg.exe")
    return ichki if os.path.isfile(ichki) else shutil.which("ffmpeg")


def tozala(kun=2):
    if not os.path.isdir(TMP):
        return
    chegara = time.time() - kun * 86400
    for nom in os.listdir(TMP):
        p = os.path.join(TMP, nom)
        try:
            if os.path.isfile(p) and os.path.getmtime(p) < chegara:
                os.remove(p)
        except OSError:
            pass


def wav_yoz(pcm, rate, yol):
    """Gemini 16-bit mono PCM qaytaradi: WAV sarlavhasi bilan o'raymiz."""
    with wave.open(yol, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


def oggga(wav):
    """Telegram ovozli xabari faqat OGG/Opus. ffmpeg bo'lmasa WAV qaytadi."""
    ff = ffmpeg()
    if not ff:
        return wav
    ogg = os.path.splitext(wav)[0] + ".ogg"
    r = subprocess.run([ff, "-y", "-loglevel", "error", "-i", wav, "-c:a", "libopus", "-b:a", "32k",
                        "-ar", "48000", "-ac", "1", ogg], capture_output=True)
    if r.returncode == 0 and os.path.isfile(ogg):
        os.remove(wav)
        return ogg
    return wav


def main():
    if len(sys.argv) < 2 or not sys.argv[1].strip():
        print('ishlatish: nutq.py "<matn>" [chiqish-fayl]')
        sys.exit(1)
    matn = sys.argv[1]
    os.makedirs(TMP, exist_ok=True)
    tozala()
    chiqish = sys.argv[2] if len(sys.argv) > 2 else os.path.join(TMP, "nutq-%d.wav" % int(time.time()))
    wav = os.path.splitext(chiqish)[0] + ".wav"

    e = env()
    kalit = e.get("GEMINI_API_KEY")
    if not kalit:
        print("GEMINI_API_KEY yo'q (%s). Ovozni ulash: docs/ovoz.md" % ENV)
        sys.exit(3)
    body = json.dumps({
        "contents": [{"parts": [{"text": matn}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": e.get("GEMINI_TTS_VOICE", OVOZ)}}},
        },
    }).encode()

    birinchi = e.get("GEMINI_TTS_MODEL")
    navbat = ([birinchi] if birinchi else []) + [m for m in MODELLAR if m != birinchi]
    oxirgi = ""
    for m in navbat:
        url = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % m
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json",
                                                              "x-goog-api-key": kalit})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                out = json.load(r)
        except urllib.error.HTTPError as ex:
            oxirgi = "%s: %s %s" % (m, ex.code, ex.read().decode("utf-8", "ignore")[:200])
            if ex.code in (429, 500, 503):
                time.sleep(1)
            continue
        except Exception as ex:
            oxirgi = "%s: %s" % (m, ex)
            continue
        qism = out["candidates"][0]["content"]["parts"][0]["inlineData"]
        rate = 24000
        if "rate=" in qism.get("mimeType", ""):
            try:
                rate = int(qism["mimeType"].split("rate=")[1].split(";")[0])
            except ValueError:
                pass
        wav_yoz(base64.b64decode(qism["data"]), rate, wav)
        print(oggga(wav))
        return
    print("Gemini TTS xato: %s" % oxirgi)
    sys.exit(2)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
