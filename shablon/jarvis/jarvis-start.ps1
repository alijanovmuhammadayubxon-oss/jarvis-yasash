# Watchdog: Task Scheduler uni kirishda (JarvisStart) va har daqiqada (JarvisWatch) ishga tushiradi.
# Loop o'lgan bo'lsa qayta ochadi, begona pollerni o'ldiradi, uzilgan kanalni tiklaydi,
# limit va model xabarlarini kuzat.py ga topshiradi.
# Vazifalar "conhost.exe --headless" orqali ishlaydi: -WindowStyle Hidden har daqiqada
# oynani bir lahza ko'rsatib qo'yadi.
# Fayl ASCII: PowerShell 5.1 BOMsiz UTF-8 ni noto'g'ri o'qiydi.

$J = Join-Path $env:USERPROFILE 'jarvis'
$log = Join-Path $J 'watch.log'
$settings = Join-Path $J 'settings.json'
$vaqt = Get-Date -Format 'yyyy-MM-dd HH:mm'

# Jarayonlar ro'yxati BIR MARTA olinadi. Ikki marta olinsa task 60 soniyadan oshib,
# keyingi chaqiruv bilan ustma-ust tushadi va watchdog bir daqiqa ko'r bo'ladi.
$proc = @(Get-CimInstance Win32_Process -Filter "Name='claude.exe' OR Name='bun.exe'" -ErrorAction SilentlyContinue)

# 1 bot = 1 poller. Egasi tirik --channels claude bo'lmagan telegram pollerlari o'ldiriladi.
foreach ($w in ($proc | Where-Object { $_.Name -eq 'bun.exe' -and $_.CommandLine -like '*claude-plugins-official*telegram*' })) {
  $egasi = $proc | Where-Object { $_.ProcessId -eq $w.ParentProcessId -and $_.Name -eq 'claude.exe' } | Select-Object -First 1
  if ($egasi -and $egasi.CommandLine -like '*--channels*') { continue }
  $sabab = if ($egasi) { "claude $($egasi.ProcessId) --channels siz" } else { "egasiz poller" }
  Add-Content $log "[watch] begona telegram poller o'ldirildi ($sabab) $vaqt"
  foreach ($b in ($proc | Where-Object { $_.ParentProcessId -eq $w.ProcessId })) {
    Stop-Process -Id $b.ProcessId -Force -ErrorAction SilentlyContinue
  }
  Stop-Process -Id $w.ProcessId -Force -ErrorAction SilentlyContinue
}

# Kanal serveri (bun) uzilsa claude xabarni ko'radi, lekin javob yubora olmaydi.
# Bunda o'zimizning claude to'xtatiladi, loop uni 5 soniyada qayta ko'taradi.
foreach ($c in ($proc | Where-Object { $_.Name -eq 'claude.exe' -and $_.CommandLine -like '*--channels*telegram*' -and "$($_.CommandLine)".Contains($settings) })) {
  $yosh = (Get-Date) - $c.CreationDate
  if ($yosh.TotalSeconds -lt 90) { continue }
  $bun = $proc | Where-Object { $_.Name -eq 'bun.exe' -and $_.ParentProcessId -eq $c.ProcessId }
  if (-not $bun) {
    Add-Content $log "[watch] kanal uzilgan, claude $($c.ProcessId) qayta ishga tushirilyapti $vaqt"
    Stop-Process -Id $c.ProcessId -Force -ErrorAction SilentlyContinue
  }
}

# Limit tugagani va model almashgani haqida egasiga xabar (kuzat.py, xatosi watchdogni to'xtatmaydi).
$python = Get-ChildItem "$env:LOCALAPPDATA\Programs\Python" -Directory -Filter 'Python3*' -ErrorAction SilentlyContinue |
  Sort-Object Name -Descending | Select-Object -First 1 | ForEach-Object { Join-Path $_.FullName 'python.exe' }
if (-not $python) { $python = 'python' }
try { & $python (Join-Path $J 'kuzat.py') 2>> $log } catch {}

$pidFile = Join-Path $J 'loop.pid'
if (Test-Path $pidFile) {
  $p = Get-Content $pidFile -ErrorAction SilentlyContinue
  # Windows PID ni qayta ishlatadi: PID boshqa dasturga o'tib qolsa loop kunlab ko'tarilmay
  # qolishi mumkin. Shuning uchun buyruq qatori ham tekshiriladi.
  if ($p -and (Get-CimInstance Win32_Process -Filter "ProcessId=$p" -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like '*jarvis-loop*' })) { exit 0 }
}
Add-Content $log "[watch] loop yo'q, ishga tushiryapman $vaqt"
# Loop ALBATTA Start-Process bilan, haqiqiy oynada. Loopni `schtasks /Run` bilan to'g'ridan-to'g'ri
# ko'tarsa claude ishlaydi, lekin Telegramga javob bermaydi (TUI konsolsiz qoladi).
# Minimized: oyna haqiqiy konsol bo'lib qoladi, lekin ekranni to'smaydi.
# Qo'shtirnoq shart: foydalanuvchi nomida bo'sh joy yoki apostrof bo'lishi mumkin.
Start-Process powershell -WindowStyle Minimized -ArgumentList '-NoExit', '-ExecutionPolicy', 'Bypass', '-File', "`"$(Join-Path $J 'jarvis-loop.ps1')`""
