# Modelni almashtiradi va Jarvisni qayta ishga tushiradi.
# Ishlatish: powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\jarvis\model.ps1" opus
# Mumkin: sonnet | opus | haiku | to'liq nom (claude-...).
# Jarvis buni egasiga javob YUBORGANIDAN KEYIN chaqiradi: skript Jarvisning o'z claude'ini
# to'xtatadi, loop uni yangi model bilan `--continue` orqali qayta ko'taradi.
# Qayta ko'tarilgach "qaytdim" xabarini kuzat.py yuboradi (.model-xabar belgisi orqali).
# Fayl ASCII: PowerShell 5.1 BOMsiz UTF-8 ni noto'g'ri o'qiydi.
param([Parameter(Mandatory = $true)][string]$Model)

$J = Join-Path $env:USERPROFILE 'jarvis'
$settings = Join-Path $J 'settings.json'
$Model = $Model.Trim().ToLower()
if ($Model -notmatch '^(sonnet|opus|haiku|claude-[a-z0-9.\-]+)$') {
  Write-Output "XATO: noma'lum model '$Model'. Mumkin: sonnet, opus, haiku"
  exit 1
}

$utf8 = New-Object System.Text.UTF8Encoding $false
$s = [IO.File]::ReadAllText($settings, [Text.Encoding]::UTF8) | ConvertFrom-Json
# Bir xil model qayta so'ralsa hech narsa qilinmaydi. Bu muhim: qayta ko'tarilgan sessiya
# uzilib qolgan buyruqni takrorlasa, cheksiz qayta ishga tushish bo'lmaydi.
if ($s.model -eq $Model) {
  Write-Output "Model allaqachon $Model. Qayta ishga tushirish kerak emas."
  exit 0
}
if ($s.PSObject.Properties.Name -contains 'model') { $s.model = $Model }
else { $s | Add-Member -NotePropertyName model -NotePropertyValue $Model }
[IO.File]::WriteAllText($settings, ($s | ConvertTo-Json -Depth 20), $utf8)
[IO.File]::WriteAllText((Join-Path $J '.model-xabar'), $Model, $utf8)
Add-Content (Join-Path $J 'jarvis.log') "[model] $Model ga o'tildi $(Get-Date -Format 'yyyy-MM-dd HH:mm'), claude qayta ishga tushiriladi"
Write-Output "OK: model $Model. Jarvis hozir qayta ishga tushadi (taxminan 20-30 soniya)."

$c = @(Get-CimInstance Win32_Process -Filter "Name='claude.exe'" -ErrorAction SilentlyContinue |
  Where-Object { "$($_.CommandLine)" -like '*--channels*' -and "$($_.CommandLine)".Contains($settings) })
foreach ($p in $c) { Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue }
