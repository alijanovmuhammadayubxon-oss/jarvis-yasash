# -*- coding: utf-8 -*-
"""Ertalabki xabar va kechki hisobot: claude -p yozadi, tg.py egasiga yuboradi.

    python xabar.py brifing [--quruq]
    python xabar.py hisobot [--quruq]

--quruq: Telegramga yubormaydi, matnni ekranga chiqaradi (sinov uchun).
Task Scheduler brifing.ps1 / hisobot.ps1 orqali chaqiradi. Jurnal: xabar.log
"""
import datetime
import json
import os
import re
import shutil
import subprocess
import sys

J = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(os.path.dirname(J), "brain")
sys.path.insert(0, J)
from tg import sozlama, yubor  # noqa: E402

HAFTA = ["dushanba", "seshanba", "chorshanba", "payshanba", "juma", "shanba", "yakshanba"]
LIMIT = re.compile(r"usage limit|hit your .{0,20}limit|limit reached|rate limit", re.I)


def log(matn):
    with open(os.path.join(J, "xabar.log"), "a", encoding="utf-8") as f:
        f.write("%s %s\n" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), matn))


def muhit():
    env = os.environ.copy()
    env.pop("ANTHROPIC_API_KEY", None)
    # 1 bot = 1 poller: bu sessiya Telegram plaginini ko'tarmasin (aks holda 24/7 botni tortib oladi).
    bosh = os.path.join(J, "tg-yoq")
    os.makedirs(bosh, exist_ok=True)
    env["TELEGRAM_STATE_DIR"] = bosh
    uy = os.path.expanduser("~")
    qosh = [os.path.join(uy, ".local", "bin"), os.path.join(uy, ".bun", "bin"),
            os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "nodejs")]
    env["PATH"] = os.pathsep.join([p for p in qosh if os.path.isdir(p)] + [env.get("PATH", "")])
    env["PYTHONUTF8"] = "1"
    return env


def model():
    try:
        with open(os.path.join(J, "settings.json"), encoding="utf-8-sig") as f:
            return json.load(f).get("model") or "sonnet"
    except Exception:
        return "sonnet"


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("brifing", "hisobot"):
        print("ishlatish: xabar.py brifing|hisobot [--quruq]")
        sys.exit(1)
    tur, quruq = sys.argv[1], "--quruq" in sys.argv
    s = sozlama()
    if tur == "hisobot" and not (s.get("hisobot") or {}).get("yoqiq") and not quruq:
        log("[hisobot] o'chiq, yuborilmadi")
        return

    with open(os.path.join(J, tur + "-prompt.md"), encoding="utf-8-sig") as f:
        sorov = f.read()
    bugun = datetime.date.today()
    sorov = "Bugun %s, %s.\n\n%s" % (bugun.isoformat(), HAFTA[bugun.weekday()], sorov)
    if tur == "hisobot":
        r = subprocess.run([sys.executable, os.path.join(B, "1-tizim", "jurnal", "jurnal.py"), "hisobot",
                            bugun.isoformat()], capture_output=True, encoding="utf-8", errors="replace")
        sorov += "\n\nBUGUNGI JURNAL HISOBOTI:\n" + (r.stdout or "(bo'sh)")[:6000]

    env = muhit()
    claude = shutil.which("claude", path=env["PATH"])
    if not claude:
        log("[%s] XATO: claude topilmadi" % tur)
        sys.exit(1)
    try:
        # --no-session-persistence: bu sessiya saqlanmaydi. Aks holda 24/7 loop ~/brain da
        # `--continue` qilganda Telegram suhbati o'rniga shu brifingni davom ettirib qo'yadi.
        r = subprocess.run([claude, "-p", sorov, "--permission-mode", "bypassPermissions", "--model", model(),
                            "--no-session-persistence"],
                           cwd=B, env=env, capture_output=True, encoding="utf-8", errors="replace", timeout=900)
    except subprocess.TimeoutExpired:
        log("[%s] XATO: 15 daqiqada javob bo'lmadi" % tur)
        sys.exit(1)
    matn = (r.stdout or "").strip()
    if r.returncode != 0 or not matn or (len(matn) < 300 and LIMIT.search(matn)):
        # Limit yoki xato matni egasiga xabar bo'lib ketmasin. Limit xabarini kuzat.py alohida yuboradi.
        log("[%s] XATO: kod %s, chiqish: %s | %s" % (tur, r.returncode, matn[:200], (r.stderr or "")[:200]))
        sys.exit(1)
    if quruq:
        print(matn)
        return
    try:
        yubor(matn)
        log("[%s] yuborildi (%d belgi)" % (tur, len(matn)))
    except Exception as e:
        log("[%s] XATO: Telegramga yuborilmadi: %s" % (tur, e))
        sys.exit(1)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
