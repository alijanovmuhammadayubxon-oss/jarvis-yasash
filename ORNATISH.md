# ORNATISH — mijoz kompidagi Claude uchun yo'riqnoma

Sen hozir shu kompyuterga shaxsiy yordamchi (Jarvis) o'rnatyapsan. Yoningda o'rnatuvchi (usta) o'tiribdi. Jarvisning egasi esa boshqa odam: kompyuter egasi, u bilan Telegram orqali gaplashadi.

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

## 2. Telegram plaginini o'rnat

```powershell
claude plugin install telegram@claude-plugins-official
```

"marketplace topilmadi" degan xato chiqsa, avval `claude plugin marketplace add anthropics/claude-plugins-official`, keyin o'rnatishni takrorla. Tekshir: `claude plugin list` ro'yxatida `telegram` bo'lsin.

Plagin global yoqiq qolishi mumkin, 6-bosqichdagi skript uni o'zi o'chiradi. U faqat Jarvis sessiyasida yoqiladi.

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

## 7. Jarvisni ishga tushir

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

## 8. Egasiga birinchi xabar

```powershell
python "$env:USERPROFILE\jarvis-yasash\skriptlar\toldir.py" --salom
```

Ustaga ayt: "Egasining Telegramiga Jarvisdan xabar bordi. Egasi 'ha' deb yozsin." Egasi yozgach, 1-2 daqiqada Jarvis javob berishi kerak: bu ham Telegram, ham butun tizim ishlayotganining isboti.

Javob kelmasa: 7-bosqichdagi tekshiruvni qaytar, `~/jarvis/watch.log` ni ham ko'r.

## 9. Yakun

Ustaga qisqa xulosa ber:

- Bot nomi va egasi (ism, username).
- Model: Sonnet. Egasi Telegramda `/model opus` deb almashtira oladi.
- Ovoz: Gemini kaliti bor yoki yo'q.
- Kompyuter yoqilib, akkauntga kirilishi bilan Jarvis o'zi ishga tushadi. Oynani yopmaslik kerak.
- Tanishuv intervyusini egasi Telegramda Jarvis bilan o'zi o'tkazadi (10-15 daqiqa).
