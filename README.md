# Jarvis yasash

Windows kompyuterga shaxsiy AI yordamchi (Jarvis) o'rnatish paketi. Jarvis egasi bilan Telegramda gaplashadi, kompyuter yoqilishi bilan o'zi ishga tushadi va kun bo'yi ishlaydi. Miyasi oddiy fayllarda turadi va Obsidian'da ochiladi.

Bu fayl **o'rnatuvchi uchun**. Mijoz kompidagi Claude o'qiydigan yo'riqnoma esa `ORNATISH.md` da.

## Mijoz kompida oldindan nima bo'lishi kerak

- Windows 10 yoki 11. Kompyuter kun bo'yi yoqiq va internetga ulangan turadi.
- Mijozning Claude obunasi: Pro kamida, kun bo'yi ko'p ishlatsa Max tavsiya qilinadi.
- Mijozning Telegram akkaunti (telefonida).
- Vaqt: o'rnatish ~30 daqiqa, keyin egasi bilan tanishuv 45-60 daqiqa. Egasi tanishuvda kompyuter oldida bo'lishi kerak.

## 1. Dasturlarni qo'lda o'rnating

PowerShell'ni oching va birma-bir bajaring. Bor bo'lsa o'tkazib yuboring.

```powershell
winget install --id Git.Git -e
winget install --id OpenJS.NodeJS.LTS -e
winget install --id Python.Python.3.12 -e
winget install --id Gyan.FFmpeg -e
winget install --id Obsidian.Obsidian -e
powershell -c "irm bun.sh/install.ps1 | iex"
irm https://claude.ai/install.ps1 | iex
```

ffmpeg ovozli javob uchun, Obsidian miyani ko'rish uchun kerak.

Hammasi o'rnatilgach PowerShell oynasini yopib, yangisini oching. Shunda yangi dasturlar ko'rinadi.

Tekshirish: `git --version`, `node --version`, `python --version`, `ffmpeg -version`, `bun --version`, `claude --version` buyruqlarining har biri versiya raqamini chiqarishi kerak.

## 2. Claude'ga kiring

```powershell
cd $env:USERPROFILE
claude
```

Mijozning Claude akkaunti bilan kiring (brauzer ochiladi). Kirgach shu oynada qoling.

## 3. Bitta prompt

`promptlar/ornatish.md` dagi matnni nusxalang, ichidagi havolani shu repo havolasiga almashtiring va Claude'ga yuboring. Qolganini Claude o'zi qiladi. Undan nima so'rasa, javob berasiz:

- Telegram bot tokeni (Claude BotFather'da bot ochishni o'zi tushuntiradi).
- Gemini kaliti, ixtiyoriy. Ovozli xabar uchun kerak: [docs/ovoz.md](docs/ovoz.md).
- Egasining ismi.
- Egasi botga `/start` yozishi kerak, shunda Claude uning Telegram ID'sini o'zi oladi.
- claude-code-setup tavsiyalari: Claude ko'rsatadi, qaysini qo'llashni siz aytasiz.

## 4. Birinchi ishga tushish

Jarvis oynasi ochiladi (pastki panelda, kichraytirilgan holda). **Birinchi marta oynani ochib qarang.** Claude "papkaga ishonasizmi" yoki "ruxsat rejimini qabul qilasizmi" deb so'rasa, tasdiqlang. Bu faqat bir marta bo'ladi.

Egasining Telegramiga sinov xabari keladi, u istalgan so'z yozadi, Jarvis javob beradi.

## 5. Tanishuv (terminalda)

Claude alohida oyna ochadi va egasi bilan tanishuvni boshlaydi: 9 guruh, 41 savol, eng muhimi og'riqli nuqtalar. Savollar bittalab emas, guruh-guruh beriladi: bir xabarda bir bo'limning hamma savoli, egasi ketma-ket javob beradi. 45-60 daqiqa, bir o'tirishda. Egasi o'zi yozadi yoki siz uning gapini yozib berasiz (terminalda ovoz yo'q). Uzilsa, oynani qayta ochsa qolgan joyidan davom etadi.

Oxirida Jarvis egasini xulosa qiladi, 3 ta aniq ish taklif qiladi va Telegramga "tanishdik" xabarini yuboradi.

## Yangilash

Yangi versiya chiqqanda mijoz kompidagi Claude'ga `promptlar/yangilash.md` dagi matnni yuborasiz. Kod yangilanadi, egasining miyasi va sozlamalari saqlanib qoladi.

## Jarvis qayerda turadi (mijoz kompida)

- `~/jarvis` — mashina: 24/7 loop, watchdog, skriptlar, sozlama.
- `~/brain` — miya: egasi haqidagi ma'lumot, ish, jurnal. Obsidian'da vault bo'lib ochiladi.
- `~/jarvis-yasash` — shu repo (yangilash uchun saqlanadi).

Windows Task Scheduler'da 4 ta vazifa: `JarvisStart` (kompga kirganda), `JarvisWatch` (har daqiqa tekshiradi), `JarvisBrifing` (ertalab), `JarvisHisobot` (kechqurun, standart o'chiq).

## Qo'shimcha hujjatlar

- [docs/ovoz.md](docs/ovoz.md) — ovozli xabar va ovozli javob qanday ishlaydi, keyin qanday ulanadi.
