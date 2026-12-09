# -*- coding: utf-8 -*-
"""Watchdog yordamchisi: har daqiqa jarvis-start.ps1 chaqiradi.

1. Limit: Claude obuna limiti tugasa egasiga qachon qaytishini yozadi (bot jim qolmasin).
   Belgi: 24/7 sessiya transkriptida "apiError":"usage_limit..." va "resetsAt":<unix vaqt>.
2. Model: model.ps1 qoldirgan .model-xabar bo'lsa, Jarvis qayta ko'tarilgach "qaytdim" deydi.

Xato watchdogni to'xtatmaydi: hammasi try ichida, xabar stderr ga (watch.log).
"""
import datetime
import json
import os
import re
import sys
import time

from tg import J, til, yubor

HOME = os.path.expanduser("~")
BRAIN = os.path.join(HOME, "brain")
HOLAT = os.path.join(J, ".kuzat.json")
MODEL_BELGI = os.path.join(J, ".model-xabar")

XABAR = {
    "uz": {
        "limit": "Limitim tugadi. {vaqt} da qaytaman, shu orada yozganlaringizni o'shanda ko'raman.",
        "model": "Qaytdim. Endi {model} modelida ishlayapman.",
        "ertaga": "ertaga soat {soat}",
        "bugun": "soat {soat}",
    },
    "ru": {
        "limit": "Мой лимит закончился. Вернусь {vaqt}, всё, что вы напишете, увижу тогда.",
        "model": "Я вернулся. Теперь работаю на модели {model}.",
        "ertaga": "завтра в {soat}",
        "bugun": "в {soat}",
    },
}


def x(kalit, **kw):
    return XABAR.get(til(), XABAR["uz"])[kalit].format(**kw)


def holat():
    try:
        with open(HOLAT, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def holat_yoz(h):
    with open(HOLAT, "w", encoding="utf-8") as f:
        json.dump(h, f)


def loyiha_papka():
    # Claude Code loyiha papkasi nomi: yo'ldagi harf-raqamdan boshqa har belgi "-" ga.
    return os.path.join(HOME, ".claude", "projects", re.sub(r"[^A-Za-z0-9]", "-", BRAIN))


def oxirgi_transkript():
    p = loyiha_papka()
    try:
        fl = [os.path.join(p, f) for f in os.listdir(p) if f.endswith(".jsonl")]
    except OSError:
        return None
    return max(fl, key=os.path.getmtime) if fl else None


def dum(path, n=262144):
    with open(path, "rb") as f:
        f.seek(0, 2)
        hajm = f.tell()
        f.seek(max(0, hajm - n))
        return f.read().decode("utf-8", "ignore")


def vaqt_matn(ts):
    d = datetime.datetime.fromtimestamp(ts)
    soat = d.strftime("%H:%M")
    if d.date() == datetime.date.today():
        return x("bugun", soat=soat)
    if d.date() == datetime.date.today() + datetime.timedelta(days=1):
        return x("ertaga", soat=soat)
    return d.strftime("%d.%m %H:%M")


def limit_tekshir(h):
    t = oxirgi_transkript()
    if not t or time.time() - os.path.getmtime(t) > 6 * 3600:
        return
    resets = []
    for line in dum(t).splitlines():
        if '"apiError":"usage_limit' in line:
            m = re.search(r'"resetsAt":(\d+)', line)
            if m:
                resets.append(int(m.group(1)))
    if not resets:
        return
    r = max(resets)
    if r <= time.time() or h.get("limit") == r:
        return
    yubor(x("limit", vaqt=vaqt_matn(r)))
    h["limit"] = r
    holat_yoz(h)


def model_tekshir():
    if not os.path.exists(MODEL_BELGI):
        return
    if time.time() - os.path.getmtime(MODEL_BELGI) < 25:
        return
    with open(MODEL_BELGI, encoding="utf-8-sig") as f:
        model = f.read().strip() or "?"
    yubor(x("model", model=model))
    os.remove(MODEL_BELGI)


if __name__ == "__main__":
    h = holat()
    for ish in (lambda: limit_tekshir(h), model_tekshir):
        try:
            ish()
        except Exception as e:
            sys.stderr.write("[kuzat] %s %s\n" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), e))
