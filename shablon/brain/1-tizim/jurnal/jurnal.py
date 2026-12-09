#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JURNAL — Jarvisning ish daftari. Claude Code hook'lari orqali o'zi yoziladi.

Papkalar (shu skript turgan joyda):
  1-kunlik/YYYY-MM-DD.md          kun: qaysi sessiyalar bo'ldi
  2-sessiyalar/YYYY-MM-DD-S<N>.md har sessiya: so'rovlar, natijalar, o'zgargan fayllar
  3-zaproslar/YYYY-MM-DD.jsonl    har so'rov / natija / fayl — qidiruv indeksi
  4-mavzular/<mavzu>.md           mavzu holati: "qilinganmi?" savoliga javob
  5-haftalik/YYYY-Www.md          haftalik xulosa (o'zi quriladi)
  6-oylik/YYYY-MM.md              oylik xulosa (o'zi quriladi)

ID: sessiya = 2026-07-24-S1 · so'rov = 2026-07-24-S1-Z3

Hook buyruqlari (stdin = hook JSON):
  session-start · prompt · file · stop · session-end
Jarvis buyruqlari:
  natija <ZAPROS_ID> <matn>      vazifa natijasi
  qidir <so'z...> [-m mavzu] [-n 15]
  holat <mavzu> <matn>           mavzuning hozirgi holati
  mavzular                       mavzular ro'yxati
  hisobot [YYYY-MM-DD]           kunlik hisobot matni (Telegram uchun)
  hafta [YYYY-Www|shu] · oy [YYYY-MM|shu]

Uchta yangilik:
  1. Natija o'zi yoziladi: Jarvis yozmay qolsa, Stop hook javobidan qisqa natija oladi (🤖).
  2. Uzilgan ish: sessiya boshida natijasiz qolgan so'rovlar Jarvisga eslatiladi.
  3. Kunlik hisobot: `hisobot` buyrug'i kunning qisqa xulosasini beradi.
"""
import datetime
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
SKRIPT = os.path.join(BASE, "jurnal.py")
KUNLIK = os.path.join(BASE, "1-kunlik")
SESS = os.path.join(BASE, "2-sessiyalar")
ZAPROS = os.path.join(BASE, "3-zaproslar")
MAVZU = os.path.join(BASE, "4-mavzular")
HAFTA = os.path.join(BASE, "5-haftalik")
OYLIK = os.path.join(BASE, "6-oylik")
ARXIV = os.path.join(SESS, "arxiv")
KUN_ARXIV = os.path.join(KUNLIK, "arxiv")
HOLAT = os.path.join(BASE, ".holat")
LUGAT = os.path.join(BASE, "mavzular.json")
for d in (KUNLIK, SESS, ZAPROS, MAVZU, HAFTA, OYLIK, HOLAT):
    os.makedirs(d, exist_ok=True)

MAX_PROMPT = 600
OXIRGI_ISH = 20           # mavzu faylida ko'rsatiladigan oxirgi ishlar soni
ARXIV_HAFTA = 8           # shuncha haftadan eski sessiya fayllari arxivga ko'chadi
ARXIV_OY = 3              # shuncha oydan eski kunlik fayllar arxivga ko'chadi
OY_NATIJA = 8             # oylik xulosada har mavzuga ko'rsatiladigan natijalar soni
ESLATISH_KUN = 3          # uzilgan ish shuncha kun ichidan qidiriladi
ESLATISH_MAX = 5          # bir sessiyada ko'pi bilan shuncha eslatma
AVTO_BELGI = "🤖 "        # o'zi yozilgan natija belgisi
REPLY_TOOL = "mcp__plugin_telegram_telegram__reply"
OYLAR = ["", "yanvar", "fevral", "mart", "aprel", "may", "iyun",
         "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"]


def bugun():
    return datetime.date.today().isoformat()


def soat():
    return datetime.datetime.now().strftime("%H:%M")


def hozir():
    return datetime.datetime.now().isoformat(timespec="seconds")


def rjson(path, default):
    try:
        with open(path, encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        return default


def wjson(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    os.replace(tmp, path)


def qosh(path, text):
    with open(path, "a", encoding="utf-8") as f:
        f.write(text)


def holat_yoli(sid):
    return os.path.join(HOLAT, (sid or "nomalum").replace("/", "_").replace("\\", "_") + ".json")


def qisqa(s, n=MAX_PROMPT):
    s = " ".join((s or "").split())
    return s if len(s) <= n else s[:n] + " …"


def toza(s):
    """Ko'rsatish uchun: Telegram kanal teglari (<channel ...>) olib tashlanadi."""
    return qisqa(re.sub(r"<[^>]+>", " ", s or ""), 10 ** 6)


def uy(p):
    h = os.path.expanduser("~")
    return p.replace(h, "~") if p else ""


def ichida(p, papka):
    try:
        return os.path.normcase(os.path.abspath(p)).startswith(os.path.normcase(papka))
    except Exception:
        return False


# ================================================================ MAVZU ANIQLASH
def norm(s):
    s = (s or "").lower()
    for ch in "'`’‘ʻʼ":
        s = s.replace(ch, "")
    return re.sub(r"[^a-z0-9а-яёўқғҳ\s]+", " ", s)


def lugat():
    d = rjson(LUGAT, {})
    return dict((k, v) for k, v in d.items() if not k.startswith("_") and isinstance(v, dict))


def mavzu_top(matn, cwd=""):
    """Matn + papkadan mavzu aniqlaydi. Eng ko'p moslik yutadi."""
    t = norm(matn)
    p = norm(cwd)
    ball = {}
    for nom, cfg in lugat().items():
        b = 0
        for w in cfg.get("soz", []):
            if norm(w) in t:
                b += 3
        for w in cfg.get("papka", []):
            if norm(w) in p:
                b += 2
        if b:
            ball[nom] = b
    if not ball:
        return "boshqa"
    return sorted(ball.items(), key=lambda x: -x[1])[0][0]


def jsonl_fayllar():
    try:
        return sorted(os.path.join(ZAPROS, f) for f in os.listdir(ZAPROS) if f.endswith(".jsonl"))
    except Exception:
        return []


def oqi_fayl(f):
    try:
        with open(f, encoding="utf-8", errors="ignore") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    yield json.loads(line)
                except Exception:
                    continue
    except Exception:
        return


def oqi_hammasi():
    for f in jsonl_fayllar():
        for d in oqi_fayl(f):
            yield d


def oqi_kunlar(kunlar):
    for k in kunlar:
        for d in oqi_fayl(os.path.join(ZAPROS, k + ".jsonl")):
            yield d


def yoz_jsonl(kun, obj):
    qosh(os.path.join(ZAPROS, kun + ".jsonl"), json.dumps(obj, ensure_ascii=False) + "\n")


def hook_kirish():
    try:
        raw = sys.stdin.buffer.read().decode("utf-8-sig", "ignore") if not sys.stdin.isatty() else ""
        return json.loads(raw or "{}")
    except Exception:
        return {}


# ---------------------------------------------------------------- sessiya boshi
def session_start(inp):
    sid = inp.get("session_id") or "nomalum"
    st = holat_yoli(sid)
    if os.path.exists(st):
        return rjson(st, {}).get("jid", "")

    kun = bugun()
    hisob = rjson(os.path.join(HOLAT, "kunlik-hisob.json"), {})
    n = hisob.get(kun, 0) + 1
    wjson(os.path.join(HOLAT, "kunlik-hisob.json"), {kun: n})

    jid = "%s-S%d" % (kun, n)
    cwd = inp.get("cwd") or os.getcwd()
    wjson(st, {"jid": jid, "kun": kun, "z": 0, "boshlandi": soat(),
               "cwd": cwd, "claude_id": sid, "fayllar": [], "mavzu": "boshqa"})

    f = os.path.join(SESS, jid + ".md")
    if not os.path.exists(f):
        qosh(f, ("---\nsessiya: %s\nclaude_id: %s\nsana: %s\nboshlandi: %s\n"
                 "papka: %s\ntur: sessiya\n---\n\n# Sessiya %s\n\n"
                 "> Papka: `%s` · boshlandi %s\n\n")
             % (jid, sid, kun, soat(), uy(cwd), jid, uy(cwd), soat()))
    kunlik_yarat(kun)
    try:
        hafta_tekshir()
        oy_tekshir()
    except Exception:
        pass
    return jid


def kunlik_yarat(kun):
    f = os.path.join(KUNLIK, kun + ".md")
    if not os.path.exists(f):
        qosh(f, ("---\nsana: %s\ntur: kunlik-jurnal\n---\n\n# %s — kun jurnali\n\n"
                 "> Avtomatik. Har sessiya tugaganda qator qo'shiladi.\n\n## Sessiyalar\n\n")
             % (kun, kun))
    return f


# ---------------------------------------------------------------- 2-yangilik: uzilgan ish
def tizim_xabari(matn):
    t = (matn or "").lstrip()
    return t.startswith("<task-notification") or t.startswith("<system-reminder") \
        or "usage limit has reset" in t or "/model" in t


def tugallanmagan(joriy_jid=""):
    """Oxirgi kunlarda natijasiz qolgan so'rovlar (sessiya uzilib qolgan joylar)."""
    kunlar = [(datetime.date.today() - datetime.timedelta(days=i)).isoformat()
              for i in range(ESLATISH_KUN)][::-1]
    zaproslar, natijali = [], set()
    for d in oqi_kunlar(kunlar):
        t = d.get("turi")
        if t == "zapros":
            zaproslar.append(d)
        elif t == "natija":
            natijali.add(d.get("id"))
    eslatilgan = set(rjson(os.path.join(HOLAT, "eslatildi.json"), []))
    qoldi = [z for z in zaproslar
             if z.get("id") not in natijali and z.get("id") not in eslatilgan
             and z.get("sessiya") != joriy_jid and not tizim_xabari(z.get("matn"))]
    return qoldi[-ESLATISH_MAX:]


def eslatma_matni(jid):
    qoldi = tugallanmagan(jid)
    if not qoldi:
        return ""
    eslatilgan = rjson(os.path.join(HOLAT, "eslatildi.json"), [])
    eslatilgan = (eslatilgan + [z["id"] for z in qoldi])[-500:]
    wjson(os.path.join(HOLAT, "eslatildi.json"), eslatilgan)
    qatorlar = ["- %s %s · `%s` — %s" % (z.get("vaqt", "")[:10], z.get("vaqt", "")[11:16],
                                         z.get("id"), qisqa(toza(z.get("matn")), 200)) for z in qoldi]
    return ("TUGALLANMAGAN ISHLAR (oldingi sessiya uzilib qolgan, natija yozilmagan):\n%s\n"
            "Egasiga birinchi javobingda qisqa eslat va davom ettirishni so'ra. "
            "Bajarilgan bo'lsa, natijasini `jurnal.py natija <ID>` bilan yoz." % "\n".join(qatorlar))


# ---------------------------------------------------------------- so'rov
def prompt(inp):
    sid = inp.get("session_id") or "nomalum"
    st = holat_yoli(sid)
    if not os.path.exists(st):
        session_start(inp)
    h = rjson(st, {})
    if not h.get("jid"):
        return ""
    h["z"] = h.get("z", 0) + 1
    matn = qisqa(inp.get("prompt") or "")
    # 1) matndan  2) suhbat davomi (oldingi so'rov mavzusi)  3) papkadan
    mv = mavzu_top(toza(matn), "")
    if mv == "boshqa":
        mv = h.get("mavzu") or "boshqa"
    if mv == "boshqa":
        mv = mavzu_top(matn, h.get("cwd", ""))
    h["mavzu"] = mv
    h["oxirgi"] = soat()
    wjson(st, h)

    zid = "%s-Z%d" % (h["jid"], h["z"])
    qosh(os.path.join(SESS, h["jid"] + ".md"),
         "## Z%d · %s · `%s`\n**So'rov:** %s\n\n" % (h["z"], soat(), mv, matn))
    yoz_jsonl(h["kun"], {
        "id": zid, "sessiya": h["jid"], "mavzu": mv, "vaqt": hozir(),
        "turi": "zapros", "matn": matn, "papka": uy(h.get("cwd", "")),
    })
    return zid


# ---------------------------------------------------------------- fayl
def fayl(inp):
    sid = inp.get("session_id") or "nomalum"
    st = holat_yoli(sid)
    if not os.path.exists(st):
        return ""
    h = rjson(st, {})
    ti = inp.get("tool_input") or {}
    tr = inp.get("tool_response") or {}
    p = ti.get("file_path") or ti.get("notebook_path") or (tr.get("filePath") if isinstance(tr, dict) else None)
    if not p or ichida(p, BASE):
        return ""
    p = uy(p)
    tool = inp.get("tool_name") or "?"
    fl = h.get("fayllar", [])
    if p not in fl:
        fl.append(p)
        h["fayllar"] = fl[-200:]
        wjson(st, h)
        yoz_jsonl(h.get("kun", bugun()), {
            "id": "%s-Z%d" % (h["jid"], h.get("z", 0)), "sessiya": h["jid"],
            "mavzu": h.get("mavzu", "boshqa"), "vaqt": hozir(), "turi": "fayl", "matn": p,
        })
    qosh(os.path.join(SESS, h["jid"] + ".md"), "- 📝 %s `%s` (%s)\n" % (soat(), p, tool))
    return ""


# ---------------------------------------------------------------- natija
def natija_yoz(zid, matn, mv=None, avto=False):
    m = re.match(r"^(\d{4}-\d{2}-\d{2}-S\d+)-Z(\d+)$", zid)
    if not m:
        return None
    jid, kun = m.group(1), m.group(1)[:10]
    if not mv:
        mv = "boshqa"
        for d in oqi_kunlar([kun]):
            if d.get("id") == zid and d.get("turi") == "zapros":
                mv = d.get("mavzu", "boshqa")
        if mv == "boshqa":
            mv = mavzu_top(matn)
    belgi = AVTO_BELGI if avto else ""
    qosh(os.path.join(SESS, jid + ".md"),
         "\n%s **Natija (Z%s):** %s%s\n\n" % ("🤖" if avto else "✅", m.group(2), belgi, matn))
    obj = {"id": zid, "sessiya": jid, "mavzu": mv, "vaqt": hozir(), "turi": "natija", "matn": belgi + matn}
    if avto:
        obj["avto"] = True
    yoz_jsonl(kun, obj)
    return mv


def natija(argv):
    if len(argv) < 2:
        print("ishlatish: jurnal.py natija <ZAPROS_ID> <matn>")
        return
    zid, matn = argv[0].strip(), qisqa(" ".join(argv[1:]), 1000)
    mv = natija_yoz(zid, matn)
    if not mv:
        print("noto'g'ri ID: %s (namuna: 2026-07-24-S1-Z3)" % zid)
        return
    mavzu_yangila(mv)
    print("✅ jurnal: %s · mavzu: %s" % (zid, mv))


# ---------------------------------------------------------------- 1-yangilik: natija o'zi
def transkript_dum(path, n=524288):
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)
            hajm = f.tell()
            f.seek(max(0, hajm - n))
            matn = f.read().decode("utf-8", "ignore")
    except Exception:
        return []
    qatorlar = matn.splitlines()
    if len(matn) >= n and qatorlar:
        qatorlar = qatorlar[1:]          # birinchi qator kesilgan bo'lishi mumkin
    out = []
    for q in qatorlar:
        try:
            out.append(json.loads(q))
        except Exception:
            continue
    return out


def oxirgi_javob(inp):
    """Shu turndagi oxirgi javob: avval Telegram reply matni, bo'lmasa oxirgi matn bloki."""
    tayyor = inp.get("last_assistant_message")
    if isinstance(tayyor, str) and tayyor.strip() and not re.search(r"hit your .{0,20}limit|usage limit", tayyor, re.I):
        return tayyor
    reply, matn = None, None
    for d in reversed(transkript_dum(inp.get("transcript_path") or "")):
        msg = d.get("message") or {}
        rol = msg.get("role") or d.get("type")
        c = msg.get("content")
        if rol == "user":
            # Haqiqiy so'rov (tool_result emas) — turn boshi, shu yerda to'xtaymiz.
            if isinstance(c, str) or any(isinstance(b, dict) and b.get("type") == "text" for b in (c or [])):
                break
            continue
        if rol != "assistant" or not isinstance(c, list):
            continue
        # Limit yoki API xatosi ham assistant matni bo'lib yoziladi ("You've hit your limit...").
        # U javob emas: natija sifatida olinsa, bajarilmagan ish "bajarildi" bo'lib qoladi.
        if d.get("apiError") or d.get("isApiErrorMessage") or d.get("error"):
            continue
        for b in reversed(c):
            if not isinstance(b, dict):
                continue
            if b.get("type") == "tool_use" and b.get("name") == REPLY_TOOL and reply is None:
                reply = (b.get("input") or {}).get("text")
            elif b.get("type") == "text" and matn is None and (b.get("text") or "").strip():
                matn = b.get("text")
        if reply:
            break
    return reply or matn or ""


def natijasi_bormi(kun, zid):
    for d in oqi_kunlar([kun]):
        if d.get("id") == zid and d.get("turi") == "natija":
            return True
    return False


def stop(inp):
    if inp.get("stop_hook_active"):
        return ""
    st = holat_yoli(inp.get("session_id") or "nomalum")
    if not os.path.exists(st):
        return ""
    h = rjson(st, {})
    if not h.get("jid") or not h.get("z"):
        return ""
    zid = "%s-Z%d" % (h["jid"], h["z"])
    if natijasi_bormi(h.get("kun", bugun()), zid):
        return ""
    javob = qisqa(oxirgi_javob(inp), 300)
    if javob:
        natija_yoz(zid, javob, mv=h.get("mavzu"), avto=True)
    return ""


# ---------------------------------------------------------------- mavzu holati
HOLAT_BOSH = "## Holat (hozirgi)"
HOLAT_OXIR = "## Oxirgi ishlar"


def mavzu_holat_oqi(f):
    if not os.path.exists(f):
        return "_(hali yozilmagan)_"
    with open(f, encoding="utf-8", errors="ignore") as fh:
        txt = fh.read()
    i, j = txt.find(HOLAT_BOSH), txt.find(HOLAT_OXIR)
    if i == -1:
        return "_(hali yozilmagan)_"
    blok = txt[i + len(HOLAT_BOSH):(j if j > i else len(txt))].strip()
    return blok or "_(hali yozilmagan)_"


def mavzu_yangila(mv, yangi_holat=None):
    """Mavzu faylini JSONL'dan qayta quradi. 'Holat' bo'limi saqlanadi."""
    if not mv:
        return
    f = os.path.join(MAVZU, mv + ".md")
    holat = yangi_holat if yangi_holat is not None else mavzu_holat_oqi(f)

    natijalar, fayllar, sessiyalar, zaproslar = [], [], set(), 0
    for d in oqi_hammasi():
        if d.get("mavzu") != mv:
            continue
        t = d.get("turi")
        if t == "natija":
            natijalar.append(d)
            sessiyalar.add(d.get("sessiya", ""))
        elif t == "fayl":
            if d.get("matn") not in fayllar:
                fayllar.append(d.get("matn"))
        elif t == "zapros":
            zaproslar += 1
            sessiyalar.add(d.get("sessiya", ""))
    natijalar.sort(key=lambda x: x.get("vaqt", ""))
    oxirgi_sana = (natijalar[-1]["vaqt"][:10] if natijalar else bugun())

    qatorlar = []
    for d in natijalar[-OXIRGI_ISH:][::-1]:
        qatorlar.append("- **%s** · [[%s]] · `%s` — %s"
                        % (d.get("vaqt", "")[:10], d.get("sessiya", ""), d.get("id", ""), d.get("matn", "")))

    txt = ("---\nmavzu: %s\ntur: mavzu-holati\noxirgi-tegilgan: %s\nzaproslar: %d\nsessiyalar: %d\n---\n\n"
           "# %s\n\n> Avtomatik quriladi. Faqat **Holat** bo'limini Jarvis yozadi.\n\n"
           "%s\n%s\n\n%s\n\n%s\n\n## Tegishli fayllar\n\n%s\n") % (
        mv, oxirgi_sana, zaproslar, len([s for s in sessiyalar if s]),
        mv, HOLAT_BOSH, holat, HOLAT_OXIR,
        ("\n".join(qatorlar) if qatorlar else "_(natija yozilmagan)_"),
        ("\n".join("- `%s`" % x for x in fayllar[-40:]) if fayllar else "_(yo'q)_"))
    with open(f, "w", encoding="utf-8") as fh:
        fh.write(txt)


def holat_yoz(argv):
    if len(argv) < 2:
        print("ishlatish: jurnal.py holat <mavzu> <hozirgi holat matni>")
        return
    mv = argv[0].strip()
    mavzu_yangila(mv, qisqa(" ".join(argv[1:]), 1500))
    print("✅ holat yangilandi: %s" % mv)


def mavzular_royxat():
    rows = []
    for f in sorted(os.listdir(MAVZU)):
        if not f.endswith(".md"):
            continue
        with open(os.path.join(MAVZU, f), encoding="utf-8", errors="ignore") as fh:
            txt = fh.read(400)
        s = re.search(r"oxirgi-tegilgan: (\S+)", txt)
        z = re.search(r"zaproslar: (\d+)", txt)
        rows.append((s.group(1) if s else "?", f[:-3], z.group(1) if z else "0"))
    rows.sort(reverse=True)
    if not rows:
        print("(mavzu yo'q)")
        return
    print("oxirgi-tegilgan · mavzu · so'rovlar")
    for r in rows:
        print("%s · %s · %s" % r)


# ---------------------------------------------------------------- qidiruv
def qidir(argv):
    n = 15
    if "-n" in argv:
        i = argv.index("-n")
        try:
            n = int(argv[i + 1])
            argv = argv[:i] + argv[i + 2:]
        except Exception:
            pass
    mv_filtr = None
    if "-m" in argv:
        i = argv.index("-m")
        mv_filtr = argv[i + 1] if i + 1 < len(argv) else None
        argv = argv[:i] + argv[i + 2:]
    so = [norm(w).strip() for w in argv if w.strip()]
    if not so and not mv_filtr:
        print("ishlatish: jurnal.py qidir <so'z...> [-m mavzu] [-n 15]")
        return
    qmavzu = mv_filtr or (mavzu_top(" ".join(argv)) if so else None)

    # Avval mavzu holati: so'rov yozuvi bo'lmasa ham "qilinganmi?" ga javob beradi.
    if qmavzu and qmavzu != "boshqa":
        mf = os.path.join(MAVZU, qmavzu + ".md")
        if os.path.exists(mf):
            h = mavzu_holat_oqi(mf)
            if h and h != "_(hali yozilmagan)_":
                print("╔═ MAVZU HOLATI: %s  (4-mavzular/%s.md)" % (qmavzu, qmavzu))
                for qat in qisqa(h, 900).split("\n"):
                    print("║ " + qat)
                print("╚═\n")

    zaproslar, natijalar = {}, {}
    for d in oqi_hammasi():
        t = d.get("turi")
        if t == "zapros":
            zaproslar[d.get("id")] = d
        elif t == "natija":
            natijalar.setdefault(d.get("id"), []).append(d)

    topildi = []
    for zid, z in zaproslar.items():
        mv = z.get("mavzu", "boshqa")
        if mv_filtr and mv != mv_filtr:
            continue
        nt = " ".join(x.get("matn", "") for x in natijalar.get(zid, []))
        hammasi = norm(z.get("matn", "") + " " + nt)
        ball = sum(3 for w in so if w and w in hammasi)
        if qmavzu and qmavzu != "boshqa" and mv == qmavzu:
            ball += 4
        if mv_filtr and mv == mv_filtr:
            ball += 2
        if ball <= 0:
            continue
        topildi.append((ball, z.get("vaqt", ""), zid, mv, z.get("matn", ""), nt))

    topildi.sort(key=lambda x: (x[0], x[1]), reverse=True)
    if not topildi:
        print("jurnal yozuvi topilmadi: %s%s" % (" ".join(argv),
              ("  (mavzu holati yuqorida)" if qmavzu and qmavzu != "boshqa" else "")))
        return
    print("jurnal yozuvlari: %d ta · ko'rsatilmoqda: %d ta (eng mos + eng yangi)\n"
          % (len(topildi), min(n, len(topildi))))
    for b, vaqt, zid, mv, zm, nt in topildi[:n]:
        print("%s · %s · `%s`" % (vaqt[:10], mv, zid))
        print("  ❓ %s" % qisqa(toza(zm), 160))
        print("  %s %s" % ("✅" if nt else "⬜", qisqa(nt, 220) if nt else "(natija yozilmagan)"))
    print("")


# ---------------------------------------------------------------- 3-yangilik: kunlik hisobot
def hisobot(argv):
    kun = argv[0] if argv else bugun()
    zaproslar, natijalar = [], {}
    for d in oqi_kunlar([kun]):
        t = d.get("turi")
        if t == "zapros" and not tizim_xabari(d.get("matn")):
            zaproslar.append(d)
        elif t == "natija":
            natijalar.setdefault(d.get("id"), []).append(d)
    if not zaproslar:
        print("%s: bugun ish bo'lmadi." % kun)
        return
    bajarildi, qoldi = [], []
    for z in zaproslar:
        nt = natijalar.get(z.get("id"))
        if nt:
            # Jarvis o'zi yozgan natija avto natijadan ustun.
            qolda = [x for x in nt if not x.get("avto")]
            bajarildi.append((qolda or nt)[-1].get("matn", "").replace(AVTO_BELGI, ""))
        else:
            qoldi.append(toza(z.get("matn")))
    qator = ["%s: %d ta so'rov, %d tasi bajarildi." % (kun, len(zaproslar), len(bajarildi))]
    for b in bajarildi[-12:]:
        qator.append("- " + qisqa(b, 160))
    if qoldi:
        qator.append("Tugallanmagan:")
        for q in qoldi[-5:]:
            qator.append("- " + qisqa(q, 160))
    print("\n".join(qator))


# ================================================================ HAFTALIK SIQISH
def hafta_kodi(d):
    y, w, _ = d.isocalendar()
    return "%d-W%02d" % (y, w)


def hafta_oraliq(kod):
    """'2026-W30' -> (dushanba, yakshanba)."""
    y, w = int(kod[:4]), int(kod.split("W")[1])
    d = datetime.date.fromisocalendar(y, w, 1)
    return d, d + datetime.timedelta(days=6)


def sana_matn(d1, d2):
    if d1.month == d2.month:
        return "%d–%d %s" % (d1.day, d2.day, OYLAR[d1.month])
    return "%d %s – %d %s" % (d1.day, OYLAR[d1.month], d2.day, OYLAR[d2.month])


def hafta_qur(kod):
    """Bir haftaning yozuvlarini bitta xulosaga siqadi."""
    d1, d2 = hafta_oraliq(kod)
    s1, s2 = d1.isoformat(), d2.isoformat()
    kunlar_r = [(d1 + datetime.timedelta(days=i)).isoformat() for i in range(7)]

    mavzular = {}
    sessiyalar, kunlar, fayllar_j = [], [], 0
    zaproslar_j = 0
    for d in oqi_kunlar(kunlar_r):
        kun = (d.get("vaqt") or "")[:10]
        if not (s1 <= kun <= s2):
            continue
        mv = d.get("mavzu", "boshqa")
        m = mavzular.setdefault(mv, {"z": 0, "natija": [], "fayl": []})
        t = d.get("turi")
        if t == "zapros":
            m["z"] += 1
            zaproslar_j += 1
            if d.get("sessiya") and d["sessiya"] not in sessiyalar:
                sessiyalar.append(d["sessiya"])
            if kun not in kunlar:
                kunlar.append(kun)
        elif t == "natija":
            m["natija"].append((kun, d.get("id", ""), d.get("matn", "")))
        elif t == "fayl":
            fayllar_j += 1
            if d.get("matn") not in m["fayl"]:
                m["fayl"].append(d.get("matn"))
    if not zaproslar_j:
        return None

    qism = []
    for mv, m in sorted(mavzular.items(), key=lambda x: -x[1]["z"]):
        if not m["z"] and not m["natija"]:
            continue
        qism.append("### %s — %d so'rov" % (mv, m["z"]))
        if os.path.exists(os.path.join(MAVZU, mv + ".md")):
            qism.append("> Hozirgi holat: [[%s]]" % mv)
        if m["natija"]:
            for kun, zid, matn in m["natija"][-10:]:
                qism.append("- **%s** · `%s` — %s" % (kun[5:], zid, qisqa(matn, 300)))
        else:
            qism.append("- _(natija yozilmagan)_")
        if m["fayl"]:
            qism.append("\n**Fayllar:** " + ", ".join("`%s`" % x for x in m["fayl"][:15]))
        qism.append("")

    txt = ("---\nhafta: %s\nsana: %s → %s\ntur: haftalik-xulosa\n"
           "sessiyalar: %d\nzaproslar: %d\nfayl-hodisalari: %d\n---\n\n"
           "# %s — %s\n\n"
           "> Siqilgan xulosa. Tafsilot: `1-kunlik/` va `2-sessiyalar/` da, "
           "xom yozuvlar `3-zaproslar/` da.\n\n"
           "## Mavzular bo'yicha\n\n%s\n"
           "## Kunlar\n\n%s\n\n## Sessiyalar\n\n%s\n") % (
        kod, s1, s2, len(sessiyalar), zaproslar_j, fayllar_j,
        kod, sana_matn(d1, d2),
        "\n".join(qism),
        "\n".join("- [[%s]]" % k for k in sorted(kunlar)),
        " · ".join("[[%s]]" % s for s in sorted(sessiyalar)))

    f = os.path.join(HAFTA, kod + ".md")
    with open(f, "w", encoding="utf-8") as fh:
        fh.write(txt)
    return f


def sessiya_arxivla():
    """ARXIV_HAFTA dan eski sessiya fayllarini 2-sessiyalar/arxiv/<hafta>/ ga ko'chiradi."""
    chegara = datetime.date.today() - datetime.timedelta(weeks=ARXIV_HAFTA)
    n = 0
    try:
        nomlar = [x for x in os.listdir(SESS) if x.endswith(".md")]
    except Exception:
        return 0
    for nom in nomlar:
        try:
            d = datetime.date.fromisoformat(nom[:10])
        except Exception:
            continue
        if d >= chegara:
            continue
        kod = hafta_kodi(d)
        # Xulosasi qurilmagan hafta arxivlanmaydi, aks holda ma'lumot ko'milib qoladi.
        if not os.path.exists(os.path.join(HAFTA, kod + ".md")):
            continue
        hedef = os.path.join(ARXIV, kod)
        os.makedirs(hedef, exist_ok=True)
        try:
            os.replace(os.path.join(SESS, nom), os.path.join(hedef, nom))
            n += 1
        except Exception:
            pass
    return n


def hafta_tekshir():
    """Sessiya boshida siqilmagan haftalarni siqadi. Belgi fayli yagona hakam."""
    bel_f = os.path.join(HOLAT, "hafta-tekshirildi.json")
    bel = set(rjson(bel_f, []))
    bugungi = hafta_kodi(datetime.date.today())
    kerak = set()
    try:
        nomlar = os.listdir(ZAPROS)
    except Exception:
        nomlar = []
    for nom in nomlar:
        if not nom.endswith(".jsonl"):
            continue
        try:
            k = hafta_kodi(datetime.date.fromisoformat(nom[:10]))
        except Exception:
            continue
        if k == bugungi or k in bel:
            continue
        kerak.add(k)
    if not kerak:
        return
    for k in sorted(kerak):
        hafta_qur(k)
        bel.add(k)
    wjson(bel_f, sorted(bel))
    sessiya_arxivla()


def hafta_cmd(argv):
    kod = argv[0] if argv else hafta_kodi(datetime.date.today() - datetime.timedelta(days=7))
    if kod in ("shu", "bu"):
        kod = hafta_kodi(datetime.date.today())
    f = hafta_qur(kod)
    if not f:
        print("%s: yozuv yo'q" % kod)
        return
    print("✅ haftalik xulosa: %s" % uy(f))
    a = sessiya_arxivla()
    if a:
        print("📦 arxivga ko'chdi: %d sessiya fayli (%d haftadan eski)" % (a, ARXIV_HAFTA))


# ================================================================ OYLIK SIQISH
def oy_kodi(d):
    return "%04d-%02d" % (d.year, d.month)


def oy_oraliq(kod):
    y, m = int(kod[:4]), int(kod[5:7])
    d1 = datetime.date(y, m, 1)
    d2 = (datetime.date(y + 1, 1, 1) if m == 12 else datetime.date(y, m + 1, 1)) \
        - datetime.timedelta(days=1)
    return d1, d2


def oy_qur(kod):
    """Bir oyni mavzular kesimida siqadi, har mavzuning oy oxiridagi holati bilan."""
    d1, d2 = oy_oraliq(kod)
    s1, s2 = d1.isoformat(), d2.isoformat()
    kunlar_r = [(d1 + datetime.timedelta(days=i)).isoformat() for i in range((d2 - d1).days + 1)]

    mavzular, haftalar, kunlar, sessiyalar = {}, {}, set(), set()
    fayl_hisob, zaproslar_j, fayl_hodisa = {}, 0, 0
    for d in oqi_kunlar(kunlar_r):
        kun = (d.get("vaqt") or "")[:10]
        if not (s1 <= kun <= s2):
            continue
        mv = d.get("mavzu", "boshqa")
        m = mavzular.setdefault(mv, {"z": 0, "natija": [], "kun": set()})
        t = d.get("turi")
        if t == "zapros":
            m["z"] += 1
            m["kun"].add(kun)
            zaproslar_j += 1
            kunlar.add(kun)
            sessiyalar.add(d.get("sessiya", ""))
            try:
                hk = hafta_kodi(datetime.date.fromisoformat(kun))
                haftalar[hk] = haftalar.get(hk, 0) + 1
            except Exception:
                pass
        elif t == "natija":
            m["natija"].append((kun, d.get("id", ""), d.get("matn", "")))
        elif t == "fayl":
            fayl_hodisa += 1
            fayl_hisob[d.get("matn")] = fayl_hisob.get(d.get("matn"), 0) + 1
    if not zaproslar_j:
        return None

    qism = []
    for mv, m in sorted(mavzular.items(), key=lambda x: -x[1]["z"]):
        qism.append("### %s — %d so'rov · %d kun" % (mv, m["z"], len(m["kun"])))
        hf = os.path.join(MAVZU, mv + ".md")
        if os.path.exists(hf):
            h = mavzu_holat_oqi(hf)
            if h and h != "_(hali yozilmagan)_":
                qism.append("> **Oy oxiridagi holat** ([[%s]]): %s" % (mv, qisqa(h, 400)))
        m["natija"].sort(key=lambda x: x[0])
        if m["natija"]:
            for kun, zid, matn in m["natija"][-OY_NATIJA:][::-1]:
                qism.append("- **%s** · `%s` — %s" % (kun[5:], zid, qisqa(matn, 220)))
            if len(m["natija"]) > OY_NATIJA:
                qism.append("- _…yana %d natija — haftalik fayllarda_" % (len(m["natija"]) - OY_NATIJA))
        else:
            qism.append("- _(natija yozilmagan)_")
        qism.append("")

    top = sorted(fayl_hisob.items(), key=lambda x: -x[1])[:20]
    txt = ("---\noy: %s\nsana: %s → %s\ntur: oylik-xulosa\n"
           "sessiyalar: %d\nzaproslar: %d\nfayl-hodisalari: %d\nmavzular: %d\n---\n\n"
           "# %s — %s %d\n\n"
           "> Eng siqilgan qatlam. Haftalik tafsilot: `5-haftalik/`, kunlik: `1-kunlik/`, "
           "xom yozuvlar: `3-zaproslar/`.\n\n"
           "## Mavzular (faollik bo'yicha)\n\n%s\n"
           "## Haftalar\n\n%s\n\n## Eng ko'p tegilgan fayllar\n\n%s\n") % (
        kod, s1, s2, len([s for s in sessiyalar if s]), zaproslar_j, fayl_hodisa,
        len(mavzular), kod, OYLAR[d1.month], d1.year,
        "\n".join(qism),
        "\n".join("- [[%s]] · %d so'rov" % (k, haftalar[k]) for k in sorted(haftalar)) or "—",
        "\n".join("- `%s` (%d marta)" % (f, c) for f, c in top) or "—")

    f = os.path.join(OYLIK, kod + ".md")
    with open(f, "w", encoding="utf-8") as fh:
        fh.write(txt)
    return f


def kunlik_arxivla():
    """ARXIV_OY dan eski kunlik fayllarni 1-kunlik/arxiv/<oy>/ ga ko'chiradi."""
    bugun_d = datetime.date.today()
    y, m = bugun_d.year, bugun_d.month - ARXIV_OY
    while m <= 0:
        m += 12
        y -= 1
    chegara = datetime.date(y, m, 1)
    n = 0
    try:
        nomlar = [x for x in os.listdir(KUNLIK) if x.endswith(".md")]
    except Exception:
        return 0
    for nom in nomlar:
        try:
            d = datetime.date.fromisoformat(nom[:10])
        except Exception:
            continue
        if d >= chegara:
            continue
        kod = oy_kodi(d)
        if not os.path.exists(os.path.join(OYLIK, kod + ".md")):
            continue
        hedef = os.path.join(KUN_ARXIV, kod)
        os.makedirs(hedef, exist_ok=True)
        try:
            os.replace(os.path.join(KUNLIK, nom), os.path.join(hedef, nom))
            n += 1
        except Exception:
            pass
    return n


def oy_tekshir():
    """Sessiya boshida siqilmagan oylarni siqadi. Joriy oy siqilmaydi."""
    bel_f = os.path.join(HOLAT, "oy-tekshirildi.json")
    bel = set(rjson(bel_f, []))
    bugungi = oy_kodi(datetime.date.today())
    kerak = set()
    try:
        nomlar = os.listdir(ZAPROS)
    except Exception:
        nomlar = []
    for nom in nomlar:
        if not nom.endswith(".jsonl"):
            continue
        kod = nom[:7]
        if len(kod) != 7 or kod == bugungi or kod in bel:
            continue
        kerak.add(kod)
    if not kerak:
        return
    for kod in sorted(kerak):
        oy_qur(kod)
        bel.add(kod)
    wjson(bel_f, sorted(bel))
    kunlik_arxivla()


def oy_cmd(argv):
    kod = argv[0] if argv else oy_kodi(datetime.date.today().replace(day=1) - datetime.timedelta(days=1))
    if kod in ("shu", "bu"):
        kod = oy_kodi(datetime.date.today())
    f = oy_qur(kod)
    if not f:
        print("%s: yozuv yo'q" % kod)
        return
    print("✅ oylik xulosa: %s" % uy(f))
    a = kunlik_arxivla()
    if a:
        print("📦 arxivga ko'chdi: %d kunlik fayl (%d oydan eski)" % (a, ARXIV_OY))


# ---------------------------------------------------------------- sessiya oxiri
def session_end(inp):
    sid = inp.get("session_id") or "nomalum"
    st = holat_yoli(sid)
    if not os.path.exists(st):
        return ""
    h = rjson(st, {})
    jid = h.get("jid")
    if not jid:
        return ""
    kun = h.get("kun", bugun())
    fl = h.get("fayllar", [])
    sabab = inp.get("reason") or ""

    mvlar = []
    for d in oqi_kunlar(sorted({kun, bugun()})):
        if d.get("sessiya") == jid and d.get("turi") == "zapros":
            mv = d.get("mavzu", "boshqa")
            if mv not in mvlar:
                mvlar.append(mv)

    qosh(os.path.join(SESS, jid + ".md"),
         ("\n---\n\n## Yakun\n- Tugadi: %s%s\n- So'rovlar: %d\n- Mavzular: %s\n"
          "- O'zgargan fayllar: %d\n%s\n")
         % (soat(), (" (%s)" % sabab if sabab else ""), h.get("z", 0),
            ", ".join("`%s`" % m for m in mvlar) or "—", len(fl),
            "".join("  - `%s`\n" % x for x in fl[:40])))

    qosh(kunlik_yarat(kun), "- [[%s]] · %s–%s · `%s` · %d so'rov · %d fayl · %s\n"
         % (jid, h.get("boshlandi", "?"), soat(), uy(h.get("cwd", "")),
            h.get("z", 0), len(fl), ", ".join(mvlar) or "—"))
    for m in mvlar:
        mavzu_yangila(m)
    try:
        os.remove(st)
    except Exception:
        pass
    return ""


HOOK = {"session-start": session_start, "prompt": prompt, "file": fayl,
        "stop": stop, "session-end": session_end}
BUYRUQ = {"natija": natija, "qidir": qidir, "holat": holat_yoz, "hisobot": hisobot,
          "hafta": hafta_cmd, "oy": oy_cmd, "mavzular": lambda argv: mavzular_royxat()}

if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd in BUYRUQ:
        try:
            BUYRUQ[cmd](sys.argv[2:])
        except Exception as e:
            print("jurnal xato: %s" % e)
        sys.exit(0)
    try:
        if cmd not in HOOK:
            sys.exit(0)
        inp = hook_kirish()
        out = HOOK[cmd](inp) or ""
        if cmd == "session-start" and out:
            py = sys.executable or "python"
            kontekst = ("JURNAL: sessiya %s. Vazifa tugagach: \"%s\" \"%s\" natija <ZAPROS_ID> \"<natija>\". "
                        "\"Buni qilganmidik?\" savolida: \"%s\" \"%s\" qidir <so'z>." % (out, py, SKRIPT, py, SKRIPT))
            try:
                esl = eslatma_matni(out)
            except Exception:
                esl = ""
            if esl:
                kontekst += "\n\n" + esl
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "SessionStart", "additionalContext": kontekst}}, ensure_ascii=False))
        elif cmd == "prompt" and out:
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "additionalContext": "JURNAL: joriy so'rov ID = %s" % out,
            }, "suppressOutput": True}, ensure_ascii=False))
    except Exception:
        pass
    sys.exit(0)
