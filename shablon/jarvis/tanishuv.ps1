# Tanishuv intervyusi: terminalda, egasi va usta kompyuter oldida.
# Ishga tushirish: powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\jarvis\tanishuv.ps1"
# Uzilsa, shu buyruqni qayta ishga tushiring: tanishuv qolgan joyidan davom etadi.

$J = Split-Path -Parent $MyInvocation.MyCommand.Path
$B = Join-Path (Split-Path -Parent $J) 'brain'

foreach ($p in @("$env:USERPROFILE\.bun\bin", "$env:USERPROFILE\.local\bin", "$env:ProgramFiles\nodejs",
                 "$env:ProgramFiles\Git\cmd", "$env:LOCALAPPDATA\Programs\Python\Python312")) {
  if ((Test-Path $p) -and ($env:Path -notlike "*$p*")) { $env:Path = "$p;$env:Path" }
}
Remove-Item Env:ANTHROPIC_API_KEY -ErrorAction SilentlyContinue

# 1 bot = 1 poller. Bu sessiya Telegramni tinglamasligi kerak, aks holda 24/7 sessiyadan
# botni tortib oladi (409). Bo'sh papka: plagin yoqiq bo'lib qolsa ham token topolmay chiqadi.
$bosh = Join-Path $J 'tg-yoq'
New-Item -ItemType Directory -Force $bosh | Out-Null
$env:TELEGRAM_STATE_DIR = $bosh

$prompt = Join-Path $J 'intervyu.md'
if (-not (Test-Path $prompt)) {
  Write-Host "intervyu.md topilmadi: $prompt. Avval toldir.py ni ishga tushiring."
  exit 1
}

$ism = 'Jarvis'
try { $ism = (Get-Content (Join-Path $J 'sozlama.json') -Raw -Encoding UTF8 | ConvertFrom-Json).ism } catch {}
$Host.UI.RawUI.WindowTitle = "$ism - tanishuv"

# Papka ~/jarvis, ~/brain emas: 24/7 loop ~/brain da `--continue` bilan oxirgi suhbatni davom
# ettiradi. Tanishuv ~/brain da ochilsa, loop keyin Telegram suhbati o'rniga tanishuvni ochib qo'yadi.
Set-Location $J
# acceptEdits: miyaga yozish so'ralmaydi; buyruq ishga tushirish (python) usta tasdig'i bilan.
& claude --append-system-prompt-file $prompt --permission-mode acceptEdits --add-dir $B "Tanishuvni boshla."
