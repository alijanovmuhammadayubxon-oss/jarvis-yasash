# Kechki hisobot (Task Scheduler: JarvisHisobot, standart o'chiq). Ishni xabar.py qiladi.
# sozlama.json da hisobot.yoqiq false bo'lsa, xabar.py hech narsa yubormaydi.
# Fayl ASCII: PowerShell 5.1 BOMsiz UTF-8 ni noto'g'ri o'qiydi.
$J = Split-Path -Parent $MyInvocation.MyCommand.Path
$py = 'python'
try { $s = Get-Content (Join-Path $J 'sozlama.json') -Raw -Encoding UTF8 | ConvertFrom-Json; if ($s.python) { $py = $s.python } } catch {}
& $py (Join-Path $J 'xabar.py') hisobot
exit $LASTEXITCODE
