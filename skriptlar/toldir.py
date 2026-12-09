# -*- coding: utf-8 -*-
"""Jarvisni shu kompyuterga joylaydi yoki yangilaydi.

Yangi o'rnatish:
    python toldir.py --ega-ismi "Ali" --ega-id 123456789 --bot-token "123:ABC" [--gemini KALIT]
Yangilash (repo yangilangach; egasining miyasi va sozlamasi saqlanadi):
    python toldir.py
Egasiga birinchi xabar (loop ishga tushgach):
    python toldir.py --salom
Sinov (boshqa papkaga, vazifasiz):
    python toldir.py --uy D:\\sinov ... (vazifa yaratilmaydi)

Nima qiladi:
  ~/jarvis  — kod har doim yangilanadi; sozlama.json, settings.json dagi model, kalitlar saqlanadi.
  ~/brain   — faqat yo'q fayllar yoziladi (egasining ma'lumotiga tegilmaydi); jurnal.py yangilanadi.
  ~/.claude/settings.json — telegram plagini global o'chiriladi (faqat Jarvis sessiyasida yoqiladi).
  Task Scheduler — JarvisStart, JarvisWatch, JarvisBrifing, JarvisHisobot.
"""
import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
from xml.sax.saxutils import escape as xml_escape

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SH_J = os.path.join(REPO, "shablon", "jarvis")
SH_B = os.path.join(REPO, "shablon", "brain")
PLAGIN = "telegram@claude-plugins-official"

# ~/jarvis dagi, to'ldirib yoziladigan yoki alohida boshqariladigan fayllar
JARVIS_MAXSUS = {"sozlama.json", "settings.json", "JARVIS.md"}
# ~/brain dagi, yangilashda ham almashtiriladigan kod fayllari
BRAIN_KOD = {os.path.join("1-tizim", "jurnal", "jurnal.py")}
VAZIFALAR = ["JarvisStart", "JarvisWatch", "JarvisBrifing", "JarvisHisobot"]
# repodagi prompt -> ~/jarvis dagi to'ldirilgan nusxa
RENDER = {
    os.path.join("intervyu", "intervyu.md"): "intervyu.md",
    os.path.join("promptlar", "brifing.md"): "brifing-prompt.md",
    os.path.join("promptlar", "hisobot.md"): "hisobot-prompt.md",
}


def oqi(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def yoz(path, matn, bom=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as f:
        f.write(matn)


def rjson(path, default=None):
    try:
        return json.loads(oqi(path))
    except Exception:
        return default


def wjson(path, data):
    yoz(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def toldir(matn, q):
    for k, v in q.items():
        matn = matn.replace("{{%s}}" % k, str(v))
    return matn


def toldir_json(obj, q):
    if isinstance(obj, dict):
        return {k: toldir_json(v, q) for k, v in obj.items()}
    if isinstance(obj, list):
        return [toldir_json(v, q) for v in obj]
    if isinstance(obj, str):
        return toldir(obj, q)
    return obj


def birlashtir(asos, ustki):
    """Shablondagi yangi kalitlar qo'shiladi, egasining qiymatlari saqlanadi."""
    out = dict(asos)
    for k, v in ustki.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = birlashtir(out[k], v)
        else:
            out[k] = v
    return out


def env_yoz(path, kalit, qiymat):
    qatorlar, bor = [], False
    if os.path.exists(path):
        for line in oqi(path).splitlines():
            if line.split("=", 1)[0].strip() == kalit:
                qatorlar.append("%s=%s" % (kalit, qiymat))
                bor = True
            else:
                qatorlar.append(line)
    if not bor:
        qatorlar.append("%s=%s" % (kalit, qiymat))
    yoz(path, "\n".join(qatorlar) + "\n")


def sid():
    r = subprocess.run(["whoami", "/user", "/fo", "csv", "/nh"], capture_output=True, text=True)
    return r.stdout.strip().split(",")[-1].strip('"')


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ega-ismi")
    p.add_argument("--ega-id")
    p.add_argument("--bot-token")
    p.add_argument("--gemini")
    p.add_argument("--uy", help="sinov uchun boshqa uy papkasi (vazifa yaratilmaydi)")
    p.add_argument("--vazifasiz", action="store_true", help="Task Scheduler ga tegmaslik")
    p.add_argument("--salom", action="store_true", help="egasiga birinchi xabarni yuborish")
    p.add_argument("--majburiy", action="store_true",
                   help="~/jarvis boshqa tizimga tegishli bo'lsa ham ustidan yozish (ehtiyot bo'ling)")
    a = p.parse_args()

    uy = os.path.abspath(a.uy) if a.uy else os.path.expanduser("~")
    J = os.path.join(uy, "jarvis")
    B = os.path.join(uy, "brain")

    if a.salom:
        return salom(J)

    # Hech narsa yozishdan oldin: global sozlama o'qiladimi? O'qilmasa, ustidan yozib
    # egasining boshqa sozlamalarini yo'qotmaslik uchun to'xtaymiz.
    us_f = os.path.join(uy, ".claude", "settings.json")
    us = rjson(us_f) if os.path.exists(us_f) else {}
    if us is None or not isinstance(us, dict):
        print("XATO: %s o'qilmadi (JSON buzuq). Uni tuzating, keyin qayta ishga tushiring." % us_f)
        sys.exit(1)

    sozlama_f = os.path.join(J, "sozlama.json")
    eski = rjson(sozlama_f)
    bizniki = isinstance(eski, dict) and "repo" in eski and "versiya" in eski
    if os.path.isdir(J) and os.listdir(J) and not bizniki and not a.majburiy:
        # ~/jarvis bor, lekin bu paket o'rnatmagan: boshqa tizim (masalan, o'rnatuvchining o'z Jarvisi).
        # Ustidan yozilsa uning loopi, sozlamasi va Task Scheduler vazifalari buziladi.
        print("XATO: %s allaqachon bor va uni bu paket o'rnatmagan. Hech narsa o'zgartirilmadi.\n"
              "Bu kompda boshqa Jarvis ishlayotgan bo'lishi mumkin. Ishonchingiz komil bo'lsa: --majburiy" % J)
        sys.exit(1)
    yangilash = bizniki
    if not yangilash and not (a.ega_ismi and a.ega_id and a.bot_token):
        print("XATO: yangi o'rnatish uchun --ega-ismi, --ega-id va --bot-token kerak.")
        sys.exit(1)

    versiya = oqi(os.path.join(REPO, "VERSIYA")).strip()
    bugun = datetime.date.today().isoformat()

    # ---- sozlama.json
    shablon_s = json.loads(oqi(os.path.join(SH_J, "sozlama.json")))
    if yangilash:
        s = birlashtir(shablon_s, eski)
    else:
        s = shablon_s
        s["ornatilgan"] = bugun
    s["versiya"] = versiya
    s["repo"] = REPO
    s["python"] = sys.executable  # vazifalar shu Python bilan ishlaydi (Store shimi emas)
    if a.ega_ismi:
        s["ega_ismi"] = a.ega_ismi
    if a.ega_id:
        s["ega_id"] = str(a.ega_id).strip()
    for k in ("ega_ismi", "ega_id"):
        if not s.get(k) or "{{" in str(s.get(k)):
            print("XATO: sozlamada %s yo'q. --%s bering." % (k, k.replace("_", "-")))
            sys.exit(1)

    q = {
        "ISM": s.get("ism") or "Jarvis",
        "EGA_ISMI": s["ega_ismi"],
        "EGA_ID": s["ega_id"],
        "JARVIS": J,
        "BRAIN": B,
        "REPO": REPO,
        "PYTHON": sys.executable,
        "JURNAL": os.path.join(B, "1-tizim", "jurnal", "jurnal.py"),
        "SANA": bugun,
        "VERSIYA": versiya,
    }
    os.makedirs(J, exist_ok=True)
    wjson(sozlama_f, s)
    print("sozlama.json: %s" % ("yangilandi (egasining qiymatlari saqlandi)" if yangilash else "yaratildi"))

    # ---- ~/jarvis kod fayllari (har doim yangilanadi)
    n = 0
    for nom in os.listdir(SH_J):
        manba = os.path.join(SH_J, nom)
        if nom in JARVIS_MAXSUS or os.path.isdir(manba) or nom.endswith(".pyc"):
            continue
        matn = oqi(manba)
        # .ps1 BOM bilan: PowerShell 5.1 BOMsiz UTF-8 ni ANSI deb o'qiydi.
        yoz(os.path.join(J, nom), matn, bom=nom.endswith(".ps1"))
        n += 1
    yoz(os.path.join(J, "JARVIS.md"), toldir(oqi(os.path.join(SH_J, "JARVIS.md")), q))
    # Sessiyalar to'g'ridan-to'g'ri o'qiydigan promptlar: {{...}} shu yerda to'ldiriladi,
    # repodagi nusxa xom qoladi (repodan o'qilsa yo'llar bo'sh {{BRAIN}} bo'lib qolardi).
    for manba, nom in RENDER.items():
        yoz(os.path.join(J, nom), toldir(oqi(os.path.join(REPO, manba)), q))
    os.makedirs(os.path.join(J, "tg-yoq"), exist_ok=True)
    print("~/jarvis: %d ta kod fayli + JARVIS.md + %d ta prompt" % (n, len(RENDER)))

    # ---- settings.json (model saqlanadi)
    st_f = os.path.join(J, "settings.json")
    st = toldir_json(json.loads(oqi(os.path.join(SH_J, "settings.json"))), q)
    eski_st = rjson(st_f)
    if eski_st and eski_st.get("model"):
        st["model"] = eski_st["model"]
    wjson(st_f, st)
    print("settings.json: model = %s" % st.get("model"))

    # ---- kalitlar
    tg_dir = os.path.join(J, "tg")
    os.makedirs(tg_dir, exist_ok=True)
    if a.bot_token:
        env_yoz(os.path.join(tg_dir, ".env"), "TELEGRAM_BOT_TOKEN", a.bot_token.strip())
        print("bot tokeni: yozildi (tg/.env)")
    elif not os.path.exists(os.path.join(tg_dir, ".env")):
        print("OGOHLANTIRISH: bot tokeni yo'q (tg/.env). --bot-token bering.")
    acc_f = os.path.join(tg_dir, "access.json")
    acc = rjson(acc_f) or {}
    if a.ega_id or not acc:
        acc.update({"dmPolicy": "allowlist", "allowFrom": [s["ega_id"]],
                    "groups": acc.get("groups", {}), "pending": {}, "ackReaction": acc.get("ackReaction", "👀")})
        wjson(acc_f, acc)
        print("access.json: faqat egasi (%s)" % s["ega_id"])
    if a.gemini:
        env_yoz(os.path.join(J, ".env"), "GEMINI_API_KEY", a.gemini.strip())
        print("Gemini kaliti: yozildi (.env)")

    # ---- ~/brain (egasining fayllariga tegilmaydi)
    yangi, kod = 0, 0
    for ildiz, _, fayllar in os.walk(SH_B):
        for nom in fayllar:
            if nom.endswith(".pyc"):
                continue
            manba = os.path.join(ildiz, nom)
            nisbiy = os.path.relpath(manba, SH_B)
            maqsad = os.path.join(B, nisbiy)
            if nisbiy in BRAIN_KOD:
                os.makedirs(os.path.dirname(maqsad), exist_ok=True)
                shutil.copyfile(manba, maqsad)
                kod += 1
            elif not os.path.exists(maqsad):
                yoz(maqsad, toldir(oqi(manba), q))
                yangi += 1
    print("~/brain: %d ta yangi fayl, %d ta kod yangilandi, qolgani saqlandi" % (yangi, kod))

    # Obsidian: ~/brain vault bo'lib ochiladi. Sozlama faqat birinchi marta yoziladi,
    # keyin egasi Obsidian'da nimani o'zgartirsa o'zida qoladi.
    obs = os.path.join(B, ".obsidian", "app.json")
    if not os.path.exists(obs):
        wjson(obs, {
            "alwaysUpdateLinks": True,       # fayl ko'chsa havolalar o'zi yangilanadi
            "newLinkFormat": "shortest",     # [[fayl-nomi]], yo'lsiz
            "useMarkdownLinks": False,
            "attachmentFolderPath": "./fayllar",
            "userIgnoreFilters": ["1-tizim/jurnal/"],
        })
        print("Obsidian sozlamasi: yozildi (~/brain/.obsidian)")

    # ---- global sozlama: telegram plagini faqat Jarvis sessiyasida (us yuqorida tekshirilgan)
    us.setdefault("enabledPlugins", {})[PLAGIN] = False
    us["skipDangerousModePermissionPrompt"] = True
    wjson(us_f, us)
    print("~/.claude/settings.json: telegram plagini global o'chiq")

    # ---- vazifalar
    if a.uy or a.vazifasiz:
        print("vazifalar: o'tkazib yuborildi (%s)" % ("sinov" if a.uy else "--vazifasiz"))
    else:
        vazifalar(J, s)

    print("\nTAYYOR. Versiya %s. Jarvisni yoqish: schtasks /Run /TN JarvisWatch" % versiya)


def keyingi(hhmm):
    """Eng yaqin kelajakdagi HH:MM. O'tib ketgan vaqt berilsa, ertangi kun:
    aks holda StartWhenAvailable vazifani o'rnatishdan darhol keyin ishga tushirib yuboradi."""
    hozir = datetime.datetime.now()
    h, m = [int(x) for x in hhmm.split(":")]
    t = hozir.replace(hour=h, minute=m, second=0, microsecond=0)
    if t <= hozir:
        t += datetime.timedelta(days=1)
    return t.strftime("%Y-%m-%dT%H:%M:%S")


def vazifalar(J, s):
    foydalanuvchi = sid()
    bugun = datetime.date.today().isoformat()
    hisobot = s.get("hisobot") or {}
    q = {
        "USER_SID": foydalanuvchi,
        "JARVIS": xml_escape(J),
        "BOSHLANISH": bugun + "T00:00:00",
        "BRIFING_BOSHI": keyingi(s.get("brifing_vaqti") or "08:00"),
        "HISOBOT_BOSHI": keyingi(hisobot.get("vaqt") or "21:00"),
        "HISOBOT_YOQIQ": "true" if hisobot.get("yoqiq") else "false",
    }
    for nom in VAZIFALAR:
        xml = toldir(oqi(os.path.join(SH_J, "vazifalar", nom + ".xml")), q)
        fd, tmp = tempfile.mkstemp(suffix=".xml")
        os.close(fd)
        with open(tmp, "w", encoding="utf-16") as f:
            f.write(xml)
        r = subprocess.run(["schtasks", "/Create", "/TN", nom, "/XML", tmp, "/F"], capture_output=True, text=True)
        os.remove(tmp)
        holat = "ok" if r.returncode == 0 else "XATO: " + (r.stderr or r.stdout).strip()
        print("vazifa %s: %s" % (nom, holat))


def salom(J):
    s = rjson(os.path.join(J, "sozlama.json"))
    if not s:
        print("XATO: Jarvis o'rnatilmagan (sozlama.json yo'q).")
        sys.exit(1)
    matn = toldir(oqi(os.path.join(REPO, "promptlar", "birinchi-xabar.md")),
                  {"EGA_ISMI": s.get("ega_ismi", ""), "ISM": s.get("ism", "Jarvis")})
    # Fayl boshida o'rnatuvchi uchun izoh, "---" qatoridan keyin xabarning o'zi.
    if "\n---\n" in matn:
        matn = matn.split("\n---\n", 1)[1]
    matn = matn.strip()
    sys.path.insert(0, J)
    from tg import yubor  # noqa: E402
    yubor(matn)
    print("Birinchi xabar yuborildi.")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
