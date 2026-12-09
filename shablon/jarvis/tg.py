# -*- coding: utf-8 -*-
"""Telegram Bot API orqali egasiga xabar yuborish.

Plagin pollerini ko'tarmaydi (faqat sendMessage), shuning uchun 24/7 sessiyaga xalal bermaydi.
Brifing, hisobot, limit va model xabarlari shu orqali ketadi.

    python tg.py "matn"
    python tg.py -            (matn stdin dan)

    from tg import yubor
    yubor("matn")
"""
import json
import os
import sys
import urllib.parse
import urllib.request

J = os.path.dirname(os.path.abspath(__file__))


def _env(path):
    d = {}
    try:
        with open(path, encoding="utf-8-sig") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                d[k.strip()] = v.strip().strip('"').strip("'")
    except OSError:
        pass
    return d


def sozlama():
    try:
        with open(os.path.join(J, "sozlama.json"), encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        return {}


def til():
    return (sozlama().get("til") or "uz").lower()[:2]


def token():
    return (os.environ.get("TELEGRAM_BOT_TOKEN")
            or _env(os.path.join(J, "tg", ".env")).get("TELEGRAM_BOT_TOKEN", ""))


def yubor(matn, chat_id=None):
    matn = (matn or "").strip()
    if not matn:
        return False
    t = token()
    cid = str(chat_id or sozlama().get("ega_id") or "")
    if not t or not cid:
        raise RuntimeError("bot tokeni yoki ega_id topilmadi")
    url = "https://api.telegram.org/bot%s/sendMessage" % t
    for i in range(0, len(matn), 4000):
        data = urllib.parse.urlencode({"chat_id": cid, "text": matn[i:i + 4000]}).encode()
        with urllib.request.urlopen(url, data=data, timeout=20) as r:
            javob = json.load(r)
        if not javob.get("ok"):
            raise RuntimeError("Telegram rad etdi: %s" % javob)
    return True


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('ishlatish: python tg.py "matn"   yoki   python tg.py -')
        sys.exit(1)
    m = sys.stdin.read() if sys.argv[1] == "-" else " ".join(sys.argv[1:])
    try:
        yubor(m)
        print("yuborildi")
    except Exception as e:
        print("XATO: %s" % e)
        sys.exit(1)
