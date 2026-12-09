# -*- coding: utf-8 -*-
"""PreToolUse hook: xavfli ishdan oldin egasidan Telegram tugmasi orqali tasdiq so'raydi.

STANDART O'CHIQ (sozlama.json: "tugmali_tasdiq": false). Sinov bot bilan tekshirilgach yoqiladi.
Sabab: Telegram plagini ruxsat so'rovini tugma bilan egasiga yuboradi, lekin bu bypass
rejimida ishlashi hali sinalmagan. Ishlamasa claude terminalda so'rov kutib qotib qoladi.

Yoqilganda xavfli buyruqqa "ask" qaytaradi: Claude Code ruxsat so'raydi, plagin uni
egasiga "Ruxsat / Rad" tugmalari bilan yuboradi.
Yoqilmagan holatda tasdiqni Jarvisning o'zi so'raydi (JARVIS.md, "Tasdiq" bo'limi).
"""
import json
import os
import re
import sys

J = os.path.dirname(os.path.abspath(__file__))

XAVF = [
    # Faqat buyruq o'rnida: qator boshi, ; & | ( dan keyin yoki "cmd /c" dan keyin.
    # "grep del" kabi argumentlar ushlanmaydi.
    ("O'chirish", r"(^|[;&|(]\s*|/c\s+)\s*(rm|rmdir|rd|del|erase|Remove-Item|Clear-RecycleBin|Format-Volume|diskpart)(\s|$)"),
    ("Diskni formatlash", r"(^|[;&|(]\s*|/c\s+)\s*format\s+[a-z]:"),
    ("Dastur o'rnatish", r"winget\s+(install|upgrade)|choco\s+install|scoop\s+install|msiexec"
                          r"|pip3?\s+install|-m\s+pip\s+install|npm\s+(i|install)\s+(-g|--global)"
                          r"|Install-Module|Install-Package|Add-AppxPackage"),
    ("Yuklab olib ishga tushirish", r"(irm|iwr|Invoke-RestMethod|Invoke-WebRequest|curl|wget)\b.*\|\s*(iex|Invoke-Expression)"),
    ("Windows sozlamasi", r"reg(\.exe)?\s+(add|delete|import)|(Set|New|Remove)-ItemProperty\s+.*HK(LM|CU)"
                          r"|Set-MpPreference|Add-MpPreference|netsh\s+advfirewall|(Set|New|Remove)-NetFirewall"
                          r"|New-LocalUser|net\s+(user|localgroup)|Add-LocalGroupMember|bcdedit|Set-ExecutionPolicy"
                          r"|schtasks(\.exe)?\s+/(create|delete|change)|(Un)?Register-ScheduledTask"
                          r"|sc(\.exe)?\s+(config|delete)|Set-Service"),
    ("Kompyuterni o'chirish/qayta yoqish", r"Restart-Computer|Stop-Computer|shutdown(\.exe)?\s"),
    ("Masofaviy kirish", r"fDenyTSConnections|Enable-PSRemoting|sshd|anydesk|teamviewer|rustdesk|ngrok|OpenSSH\.Server"),
]
REPLY = "mcp__plugin_telegram_telegram__reply"


def sozlama():
    try:
        with open(os.path.join(J, "sozlama.json"), encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        return {}


def sabab(inp):
    nom = inp.get("tool_name") or ""
    ti = inp.get("tool_input") or {}
    if nom in ("Bash", "PowerShell"):
        cmd = ti.get("command") or ""
        for tur, naqsh in XAVF:
            if re.search(naqsh, cmd, re.IGNORECASE | re.MULTILINE):
                return "%s: %s" % (tur, cmd[:300])
    if nom == REPLY:
        files = ti.get("files") or []
        if len(files) > 5:
            return "Bir martada %d ta fayl yuborish" % len(files)
        for p in files:
            if re.search(r"\.(zip|7z|rar|tar|gz)$", p, re.IGNORECASE) or os.path.isdir(p):
                return "Papka yoki arxiv yuborish: %s" % p
    return None


def main():
    if not sozlama().get("tugmali_tasdiq"):
        return
    try:
        inp = json.loads(sys.stdin.buffer.read().decode("utf-8-sig", "ignore") or "{}")
    except Exception:
        return
    s = sabab(inp)
    if s:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": "Xavfli ish, egasining tasdig'i kerak. " + s,
        }}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
