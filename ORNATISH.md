# ORNATISH — mijoz kompidagi Claude uchun yo'riqnoma

Sen hozir shu kompyuterga shaxsiy yordamchi (Jarvis) o'rnatyapsan. Yoningda o'rnatuvchi (usta) o'tiribdi. Jarvisning egasi esa boshqa odam: kompyuter egasi. Jarvis u bilan Telegram orqali gaplashadi, birinchi tanishuv esa shu kompyuterda, terminalda o'tadi (10-bosqich).

## Qoidalar

- Usta bilan o'zbekcha, qisqa gaplash. Har bosqich oxirida bir qatorda nima bo'lganini ayt.
- Bosqichlarni tartib bilan bajar, birortasini tashlab ketma. Har bosqichni tekshirmasdan keyingisiga o'tma.
- Ustadan faqat u bera oladigan narsani so'ra: token, kalit, ism, Telegramdagi harakat. Qolganini o'zing bajar.
- Bot tokeni va kalitlarni javobingda to'liq takrorlama. Kerak bo'lsa, oxirgi 4 belgisini ko'rsat.
- Kompyuterdagi boshqa narsalarga tegma. Faqat shu yo'riqnomadagi ishlar bajariladi.
- Xato chiqsa, avval o'zing sababini top va tuzat. 3 urinishdan keyin ham bo'lmasa, ustaga aniq ayt: nima xato va nima qilish kerak.
- Repo papkasi: `$env:USERPROFILE\jarvis-yasash`. Pastda u `REPO` deb ataladi.

## 1. Dasturlarni tekshir

```powershell
git --version; node --version; python --version; bun --version; claude --version
```

Beshalasi versiya chiqarishi kerak. Biror dastur yo'q bo'lsa, to'xta va ustaga ayt: qaysi dastur yo'qligini va README.md ning 1-bo'limida o'rnatish buyrug'i borligini. Usta o'rnatib, yangi oyna ochgach shu bosqichni qaytadan tekshir.

`python` Microsoft Store oynasini ochsa yoki topilmasa, Python haqiqatan o'rnatilmagan: ustaga ayt.

Ikkita dastur ixtiyoriy, yo'q bo'lsa to'xtama, faqat ustaga ayt:

```powershell
ffmpeg -version | Select-Object -First 1
Test-Path "$env:LOCALAPPDATA\Programs\Obsidian\Obsidian.exe"
```

- ffmpeg yo'q: ovozli javob ovozli xabar emas, fayl bo'lib boradi. O'rnatish: `winget install --id Gyan.FFmpeg -e`.
- Obsidian yo'q (`False`): egasi miyasini ko'ra olmaydi, Jarvis baribir ishlaydi. O'rnatish: `winget install --id Obsidian.Obsidian -e`.

## 2. Plaginlarni o'rnat

```powershell
claude plugin install telegram@claude-plugins-official
claude plugin install claude-code-setup@claude-plugins-official
claude plugin marketplace add obsidianmd/obsidian-skills
claude plugin install obsidian@obsidian-skills
```

- `telegram` — Jarvis egasi bilan Telegramda gaplashadi.
- `claude-code-setup` — Anthropic'ning rasmiy skilli, 7-bosqichda ishlatiladi.
- `obsidian` — Obsidian'ning rasmiy skillari: Jarvis miyani Obsidian formatida (havola, xususiyat) yozadi.

"marketplace topilmadi" degan xato chiqsa, avval `claude plugin marketplace add anthropics/claude-plugins-official`, keyin o'rnatishni takrorla. Tekshir: `claude plugin list` ro'yxatida uchalasi bo'lsin.

Telegram plagini global yoqiq qolishi mumkin, 6-bosqichdagi skript uni o'zi o'chiradi. U faqat Jarvis sessiyasida yoqiladi.

## 3. Telegram bot

Ustaga shuni ayt (so'zma-so'z bo'lishi shart emas):

> Egasining telefonida Telegramni oching va @BotFather ga yozing:
> 1. `/newbot` yuboring.
> 2. Botga ism bering, masalan "Ali Jarvis".
> 3. Username bering, oxiri `bot` bilan tugashi kerak, masalan `ali_jarvis_bot`.
> 4. BotFather bergan tokenni (`123456789:AA...` ko'rinishida) shu yerga yuboring.

Bot egasining akkauntida ochilgani yaxshi: keyin botni boshqarish uning qo'lida bo'ladi.

## 4. Gemini kaliti (ixtiyoriy)

Ustadan so'ra: "Ovozli xabarlar uchun Gemini kaliti bormi? Bo'lmasa o'tkazib yuboramiz, keyin qo'shsa ham bo'ladi."

Kaliti yo'q, lekin xohlasa: https://aistudio.google.com/apikey sahifasida egasining Google akkaunti bilan "Create API key" bosiladi.

## 5. Egasining ismi va Telegram ID'si

Ustadan egasining ismini so'ra. Jarvis unga shu ism bilan murojaat qiladi.

Keyin ID ni ol:

```powershell
python "$env:USERPROFILE\jarvis-yasash\skriptlar\ega_id.py" --bot-token "<TOKEN>"
```

Skript bot nomini chiqarib kutadi. Ustaga ayt: "Egasi Telegramda @<bot_nomi> ni ochib, Start tugmasini bossin." Skript 3 daqiqa kutadi va egasining ID, ismi va username'ini chiqaradi.

Ustaga topilgan ism va username'ni ko'rsat: "Bu egasimi?" Ha desa davom et. Begona odam bo'lsa, qayta ishga tushir.

## 6. Jarvisni joylashtir

```powershell
python "$env:USERPROFILE\jarvis-yasash\skriptlar\toldir.py" --ega-ismi "<ISM>" --ega-id "<ID>" --bot-token "<TOKEN>" --gemini "<KALIT>"
```

Gemini kaliti bo'lmasa `--gemini` ni yozma. Natijada har qator "ok" yoki "yozildi" bo'lishi kerak, oxirida `TAYYOR`. Biror vazifa "XATO" bersa, xato matnini o'qib tuzat va qayta ishga tushir (skriptni qayta ishlatish xavfsiz).

Skript "`~/jarvis` allaqachon bor va uni bu paket o'rnatmagan" desa, TO'XTA va ustaga ayt: bu kompda boshqa yordamchi ishlayotgan bo'lishi mumkin. `--majburiy` ni faqat usta aniq aytsa qo'sh. "`settings.json` o'qilmadi" desa, o'sha faylni ustaga ko'rsat, o'zing qayta yozma.

Skript nima qiladi: `~/jarvis` (mashina) va `~/brain` (miya) papkalarini yaratadi, tokenni `~/jarvis/tg/.env` ga, egasining ID sini `~/jarvis/tg/access.json` ga yozadi (bot faqat egasiga javob beradi), Task Scheduler'da 4 ta vazifa ochadi.

## 7. Obsidian va claude-code-setup

**Obsidian.** Miya (`~/brain`) Obsidian'da ochiladi: egasi o'z miyasini ko'radi, Jarvis esa obsidian plagini orqali fayllarni Obsidian formatida yozadi. Ustaga ayt:

> Obsidian'ni oching, "Open folder as vault" ni bosing va `C:\Users\<foydalanuvchi>\brain` papkasini tanlang. "Bosh sahifa" faylini oching: miya xaritasi shu.

Obsidian o'rnatilmagan bo'lsa, bu qadamni o'tkazib yubor va yakunda ustaga eslat. Jarvis Obsidian'siz ham ishlaydi: miya oddiy fayllar.

**claude-code-setup.** Bu Anthropic'ning rasmiy skilli: o'rnatilgan tizimni tahlil qilib, qo'shimcha avtomatlashtirish tavsiya qiladi (hook, skill, MCP server, subagent). U faqat o'qiydi va tavsiya beradi, o'zi hech narsa o'rnatmaydi.

`claude-automation-recommender` skillini ishga tushir: `~/jarvis` va `~/brain` ni tahlil qilsin. Skill shu sessiyada ko'rinmasa (plagin hozir o'rnatildi), yangi sessiyada ishga tushir:

```powershell
$env:TELEGRAM_STATE_DIR = "$env:USERPROFILE\jarvis\tg-yoq"
cd "$env:USERPROFILE\brain"
claude -p "claude-automation-recommender skilli bilan shu papkani va $env:USERPROFILE\jarvis ni tahlil qil. Bu shaxsiy yordamchi: Telegram orqali 24/7 ishlaydi, miyasi shu papkada. Eng foydali 3-5 tavsiyani o'zbekcha, qisqa yoz." --no-session-persistence
```

Natijani ustaga ko'rsat: har tavsiya bitta qator, nima beradi. Usta tanlaganini qo'lla, qolganini qo'llama. Telegram plaginiga va `~/jarvis/settings.json` dagi hooklarga tegadigan tavsiyani qo'llama: ular 24/7 ishni buzishi mumkin.

## 8. Jarvisni ishga tushir

```powershell
schtasks /Run /TN JarvisWatch
```

Pastki panelda kichraytirilgan "Jarvis 24/7" oynasi paydo bo'ladi. Ustaga ayt:

> Shu oynani bir marta ochib qarang. Claude "bu papkaga ishonasizmi" yoki "ruxsat rejimini qabul qilasizmi" deb so'rasa, tasdiqlang. Bu faqat birinchi marta bo'ladi. Keyin oynani yana kichraytiring, yopmang.

1 daqiqa kutib tekshir:

```powershell
Get-CimInstance Win32_Process -Filter "Name='claude.exe' OR Name='bun.exe'" |
  Select-Object ProcessId, ParentProcessId, Name, @{n='buyruq'; e={ "$($_.CommandLine)".Substring(0, [Math]::Min(140, "$($_.CommandLine)".Length)) }}
```

To'g'ri holat: `--channels` bilan ishlayotgan `claude.exe` bor va uning bolasi sifatida telegram `bun.exe` bor (bun'ning ParentProcessId = claude'ning ProcessId).

Bo'lmasa, sababini qidir:
- `~/jarvis/claude-err.log` va `~/jarvis/jarvis.log` ning oxirgi qatorlari;
- oyna ichida claude savol kutib turgan bo'lishi mumkin: ustadan oynaga qarashni so'ra;
- `claude` ga mijoz akkaunti bilan kirilganmi (`claude` oynasida login so'ralmayaptimi).

## 9. Telegramni sinash

```powershell
python "$env:USERPROFILE\jarvis-yasash\skriptlar\toldir.py" --salom
```

Ustaga ayt: "Egasining Telegramiga Jarvisdan sinov xabari bordi. Egasi istalgan so'z yozsin." Egasi yozgach, 1-2 daqiqada Jarvis javob berishi kerak: bu ham Telegram, ham butun tizim ishlayotganining isboti.

Javob kelmasa: 8-bosqichdagi tekshiruvni qaytar, `~/jarvis/watch.log` ni ham ko'r.

## 10. Tanishuv (terminalda)

Tanishuv Telegramda emas, shu kompyuterda, alohida oynada o'tadi. Ustaga ayt:

> Endi Jarvis egasi bilan tanishadi: 45-60 daqiqa, bir o'tirishda. Savollar guruh-guruh keladi, har xabarda bir bo'limning savollari. Egasini kompyuter oldiga chaqiring. U o'zi yozadi yoki siz uning gapini yozib berasiz.

Usta tayyor desa, oynani och:

```powershell
Start-Process powershell -ArgumentList '-NoExit', '-ExecutionPolicy', 'Bypass', '-File', "$env:USERPROFILE\jarvis\tanishuv.ps1"
```

Yangi oynada Jarvis o'zi boshlaydi. Birinchi marta claude papkaga ishonch so'rasa, usta tasdiqlaydi. Jarvis python buyruqlarini ishga tushirishdan oldin ruxsat so'raydi: usta "ha" bosadi.

Tanishuv davomida sen kutasan. Oyna yopilib qolsa yoki uzilsa, shu buyruqni qayta ishga tushir: tanishuv qolgan joyidan davom etadi.

Usta "tugadi" desa, tekshir: `~/jarvis/sozlama.json` da `intervyu.tugadi` true, `~/brain/2-ish/muammolar.md` to'ldirilgan, egasining Telegramiga "tanishdik" xabari kelgan. Biror narsa yetishmasa, ustaga ayt.

## 11. Yakun

Ustaga qisqa xulosa ber:

- Bot nomi va egasi (ism, username). Tanishuvda yangi ism qo'yilgan bo'lsa, o'shani ayt.
- Model: Sonnet. Egasi Telegramda `/model opus` deb almashtira oladi.
- Ovoz: Gemini kaliti bor yoki yo'q. Yo'q bo'lsa, egasi keyin Telegramda kalit yuborsa, Jarvis o'zi ulaydi (`docs/ovoz.md`).
- Ertalabki xabar soati (tanishuvda aytilgan), kechki hisobot yoqiq yoki o'chiq.
- Obsidian: miya ochildimi.
- claude-code-setup: qaysi tavsiya qo'llandi.
- Kompyuter yoqilib, akkauntga kirilishi bilan Jarvis o'zi ishga tushadi. Jarvis oynasini yopmaslik kerak.
