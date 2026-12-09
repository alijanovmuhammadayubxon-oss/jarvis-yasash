# Jarvis 24/7 dvigateli (Windows). Bu oyna ochiq tursa Jarvis tirik. Yopmang.
# Watchdog (jarvis-start.ps1) bu skriptni Start-Process bilan haqiqiy oynada ochadi.
# Fayl ASCII: PowerShell 5.1 BOMsiz UTF-8 ni noto'g'ri o'qiydi.

$J = Join-Path $env:USERPROFILE 'jarvis'
$B = Join-Path $env:USERPROFILE 'brain'
$log = Join-Path $J 'jarvis.log'
$errLog = Join-Path $J 'claude-err.log'
$settings = Join-Path $J 'settings.json'
$tizim = Join-Path $J 'JARVIS.md'

$ism = 'Jarvis'
try {
  $s = [IO.File]::ReadAllText((Join-Path $J 'sozlama.json'), [Text.Encoding]::UTF8) | ConvertFrom-Json
  if ($s.ism) { $ism = $s.ism }
} catch {}
$Host.UI.RawUI.WindowTitle = "$ism 24/7"

# Task Scheduler ochgan oynada PATH to'liq bo'lmaydi: bun, node, git, claude, python qo'lda qo'shiladi.
$yollar = @("$env:USERPROFILE\.bun\bin", "$env:USERPROFILE\.local\bin", "C:\Program Files\nodejs", "C:\Program Files\Git\cmd")
$py = Get-ChildItem "$env:LOCALAPPDATA\Programs\Python" -Directory -Filter 'Python3*' -ErrorAction SilentlyContinue | Sort-Object Name -Descending | Select-Object -First 1
if ($py) { $yollar += @($py.FullName, (Join-Path $py.FullName 'Scripts')) }
foreach ($y in $yollar) { if ((Test-Path $y) -and ($env:PATH -notlike "*$y*")) { $env:PATH = "$y;$env:PATH" } }

$env:TELEGRAM_STATE_DIR = Join-Path $J 'tg'
$env:MCP_TIMEOUT = '60000'
$env:MCP_TOOL_TIMEOUT = '120000'
# API kalit qolib ketsa claude obuna o'rniga pullik API bilan ishlaydi.
Remove-Item Env:ANTHROPIC_API_KEY -ErrorAction SilentlyContinue
Remove-Item Env:ANTHROPIC_AUTH_TOKEN -ErrorAction SilentlyContinue

Set-Content -Path (Join-Path $J 'loop.pid') -Value $PID
Set-Location $B
Add-Content $log "[$ism] 24/7 rejim boshlandi $(Get-Date -Format 'yyyy-MM-dd HH:mm')"

function Tozala-Poller {
  # 1 bot = 1 poller. Oldingi claude o'lganda uning telegram polleri (bun) yetim qolib,
  # yangi sessiyaga 409 Conflict beradi va bot jim qoladi. Plagin buni o'zi `ps` bilan
  # tozalamoqchi bo'ladi, Windowsda `ps` yo'q. Shuning uchun biz tozalaymiz.
  # Faqat egasi tirik --channels claude BO'LMAGAN pollerlar o'ldiriladi: shu kompdagi
  # boshqa ishlab turgan Jarvisga tegilmaydi.
  # PowerShell 5.1 da Get-Process CommandLine bermaydi, Get-CimInstance kerak.
  $proc = @(Get-CimInstance Win32_Process -Filter "Name='claude.exe' OR Name='bun.exe'" -ErrorAction SilentlyContinue)
  foreach ($w in ($proc | Where-Object { $_.Name -eq 'bun.exe' -and $_.CommandLine -like '*claude-plugins-official*telegram*' })) {
    $egasi = $proc | Where-Object { $_.ProcessId -eq $w.ParentProcessId -and $_.Name -eq 'claude.exe' } | Select-Object -First 1
    if ($egasi -and $egasi.CommandLine -like '*--channels*') { continue }
    foreach ($b in ($proc | Where-Object { $_.ParentProcessId -eq $w.ProcessId })) {
      Stop-Process -Id $b.ProcessId -Force -ErrorAction SilentlyContinue
    }
    Stop-Process -Id $w.ProcessId -Force -ErrorAction SilentlyContinue
  }
}

while ($true) {
  Tozala-Poller
  # Ruxsat rejimi: `--dangerously-skip-permissions` bilan claude MCP ko'tarishdan oldin
  # jimgina exit=1 qilgan holatlar bo'lgan. To'g'risi `--permission-mode bypassPermissions`.
  # Telegram plagini faqat shu sessiyada yoqiladi (settings.json), global sozlamada o'chiq:
  # aks holda har oddiy claude sessiyasi ham poller ko'tarib 409 beradi.
  $arglar = @('--settings', $settings, '--channels', 'plugin:telegram@claude-plugins-official',
              '--append-system-prompt-file', $tizim, '--permission-mode', 'bypassPermissions')
  $davomli = Test-Path (Join-Path $J '.started')
  if ($davomli) {
    $arglar = @('--continue') + $arglar
  } else {
    New-Item -ItemType File -Path (Join-Path $J '.started') -Force | Out-Null
  }
  $boshi = Get-Date
  # Faqat stderr faylga (`2>>`): stdout/stdin tegilmaydi, TUI buzilmaydi.
  & claude @arglar 2>> $errLog
  $kod = $LASTEXITCODE
  $sek = [int]((Get-Date) - $boshi).TotalSeconds
  Add-Content $log "[$ism] claude chiqdi $(Get-Date -Format 'HH:mm') exit=$kod ${sek}s, 5s..."
  # `--continue` eski sessiyani tiklay olmasa claude jimgina tez chiqadi va loop cheksiz
  # aylanadi. Davomli sessiya 20 soniyadan tez xato bilan chiqsa, keyingisi toza sessiya.
  if ($davomli -and $kod -ne 0 -and $sek -lt 20) {
    Remove-Item (Join-Path $J '.started') -Force -ErrorAction SilentlyContinue
    Add-Content $log "[$ism] --continue tiklanmadi, keyingi tsikl toza sessiya $(Get-Date -Format 'HH:mm')"
  }
  Start-Sleep -Seconds 5
}
