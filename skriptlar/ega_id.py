# -*- coding: utf-8 -*-
"""Egasining Telegram ID sini botdan oladi.

    python ega_id.py --bot-token <TOKEN> [--kut 180]

1. Tokenni tekshiradi (getMe) va bot nomini chiqaradi.
2. Egasi botga /start yozishini kutadi (getUpdates).
3. Birinchi shaxsiy xabar yozgan odamning ID, ismi va username'ini JSON qilib chiqaradi.

Jarvis loopi ishga tushishidan OLDIN ishlatiladi: bitta botni bir vaqtda faqat bitta dastur
tinglay oladi. Olingan xabar "o'qildi" deb belgilanadi, Jarvis uni qayta ko'rmaydi.
"""
import argparse
import json
import sys
import time
import urllib.parse
import urllib.request


def api(token, metod, **params):
    url = "https://api.telegram.org/bot%s/%s" % (token, metod)
    data = urllib.parse.urlencode(params).encode() if params else None
    with urllib.request.urlopen(url, data=data, timeout=60) as r:
        return json.load(r)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--bot-token", required=True)
    p.add_argument("--kut", type=int, default=180, help="necha soniya kutish")
    a = p.parse_args()

    try:
        me = api(a.bot_token, "getMe")
    except Exception as e:
        print(json.dumps({"xato": "Token ishlamadi: %s" % e}, ensure_ascii=False))
        sys.exit(1)
    bot = me.get("result", {}).get("username", "?")
    print("Bot topildi: @%s. Egasi Telegramda @%s ni ochib /start bossin. Kutyapman..." % (bot, bot), flush=True)

    # Eski xabarlarni o'tkazib yuboramiz: faqat hozirdan keyin yozilgani hisoblanadi.
    offset = None
    try:
        eski = api(a.bot_token, "getUpdates", timeout=0).get("result", [])
        if eski:
            offset = eski[-1]["update_id"] + 1
    except Exception:
        pass

    tugash = time.time() + a.kut
    while time.time() < tugash:
        params = {"timeout": 25}
        if offset is not None:
            params["offset"] = offset
        try:
            upd = api(a.bot_token, "getUpdates", **params).get("result", [])
        except Exception as e:
            if "409" in str(e):
                print(json.dumps({"xato": "Botni boshqa dastur tinglayapti (409). Jarvis loopi yoqiq emasligini tekshiring."},
                                 ensure_ascii=False))
                sys.exit(1)
            time.sleep(3)
            continue
        for u in upd:
            offset = u["update_id"] + 1
            msg = u.get("message") or {}
            if (msg.get("chat") or {}).get("type") != "private":
                continue
            f = msg.get("from") or {}
            # Shu xabarni "o'qildi" qilamiz, Jarvis uni qayta olmasin.
            try:
                api(a.bot_token, "getUpdates", offset=offset, timeout=0)
            except Exception:
                pass
            print(json.dumps({"id": str(f.get("id")), "ism": f.get("first_name", ""),
                              "familiya": f.get("last_name", ""), "username": f.get("username", ""),
                              "bot": bot}, ensure_ascii=False))
            return
    print(json.dumps({"xato": "%d soniyada xabar kelmadi. Egasi botga /start yozdimi?" % a.kut}, ensure_ascii=False))
    sys.exit(1)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
