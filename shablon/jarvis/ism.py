# -*- coding: utf-8 -*-
"""Yordamchining ismini o'zgartiradi (tanishuv oxirida yoki egasi so'raganda).

    python ism.py "Bobur" [--qayta-yoqma]

1. sozlama.json dagi ism.
2. JARVIS.md va promptlar yangi ism bilan qayta yoziladi (toldir.py, vazifalarga tegmaydi).
3. Miyadagi CLAUDE.md va bosh-sahifa.md sarlavhalarida eski ism almashadi.
4. Telegram botning ko'rinadigan nomi (setMyName).
5. 24/7 sessiya qayta ishga tushadi, yangi ism bilan ko'tariladi (--qayta-yoqma bo'lsa yo'q).
"""
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request

J = os.path.dirname(os.path.abspath(__file__))
UY = os.path.dirname(J)
B = os.path.join(UY, "brain")
sys.path.insert(0, J)
from tg import sozlama, token  # noqa: E402


def main():
    arg = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not arg or not arg[0].strip():
        print('ishlatish: ism.py "<yangi ism>"')
        sys.exit(1)
    yangi = arg[0].strip()
    if len(yangi) > 32 or re.search(r'[\\/:*?"<>|{}]', yangi):
        print("XATO: ism 32 belgidan oshmasin va maxsus belgisiz bo'lsin.")
        sys.exit(1)
    s = sozlama()
    eski = s.get("ism") or "Jarvis"
    if yangi == eski:
        print("Ism allaqachon %s." % yangi)
        return

    s["ism"] = yangi
    with open(os.path.join(J, "sozlama.json"), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("sozlama: %s -> %s" % (eski, yangi))

    repo = s.get("repo")
    toldir = os.path.join(repo or "", "skriptlar", "toldir.py")
    if repo and os.path.isfile(toldir):
        cmd = [sys.executable, toldir, "--vazifasiz"]
        if os.path.normcase(UY) != os.path.normcase(os.path.expanduser("~")):
            cmd += ["--uy", UY]
        r = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace")
        print("JARVIS.md va promptlar: %s" % ("yangilandi" if r.returncode == 0 else "XATO: " + r.stdout[-300:]))
    else:
        print("OGOHLANTIRISH: repo topilmadi, JARVIS.md eski ism bilan qoldi.")

    # O'zbekcha qo'shimcha ismga yopishadi ("Jarvisning"): faqat shu qo'shimchalar bilan almashtiramiz,
    # boshqa so'z ichidagi bir xil harflarga ("Ali" -> "Alisher") tegmaymiz.
    naqsh = re.compile(r"(?<!\w)%s(?=(?:ning|ni|ga|da|dan|man|san)?(?!\w))" % re.escape(eski))
    for nom in ("CLAUDE.md", "bosh-sahifa.md"):
        p = os.path.join(B, nom)
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as f:
                t = f.read()
            t2 = naqsh.sub(yangi, t)
            if t2 != t:
                with open(p, "w", encoding="utf-8") as f:
                    f.write(t2)
    print("miya sarlavhalari: yangilandi")

    t = token()
    if t:
        try:
            data = urllib.parse.urlencode({"name": yangi}).encode()
            with urllib.request.urlopen("https://api.telegram.org/bot%s/setMyName" % t, data=data, timeout=20) as r:
                ok = json.load(r).get("ok")
            print("bot nomi: %s" % ("o'zgardi" if ok else "o'zgarmadi"))
        except Exception as e:
            # Telegram nomni tez-tez o'zgartirishni cheklaydi (429). Bu muhim emas: BotFather'da qo'lda ham bo'ladi.
            print("bot nomi: o'zgarmadi (%s). BotFather'da /setname bilan qo'lda o'zgartirsa bo'ladi." % e)

    if "--qayta-yoqma" in sys.argv:
        return
    # Faqat o'zimizning 24/7 claude (bizning settings.json + --channels). model.ps1 bilan bir xil tanlov.
    settings = os.path.join(J, "settings.json")
    ps = ("$c = @(Get-CimInstance Win32_Process -Filter \"Name='claude.exe'\" -ErrorAction SilentlyContinue | "
          "Where-Object { \"$($_.CommandLine)\" -like '*--channels*' -and \"$($_.CommandLine)\".Contains($env:JARVIS_SETTINGS) }); "
          "foreach ($p in $c) { Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue }; $c.Count")
    env = dict(os.environ, JARVIS_SETTINGS=settings)
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, encoding="utf-8",
                       errors="replace", env=env)
    print("24/7 sessiya: qayta ishga tushirildi (%s ta jarayon), 1 daqiqada %s bo'lib qaytadi" % (r.stdout.strip() or "0", yangi))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
