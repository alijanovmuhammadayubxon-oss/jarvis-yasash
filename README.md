# Jarvis yasash

Windows kompyuterga shaxsiy AI yordamchi (Jarvis) o'rnatish paketi. Jarvis egasi bilan Telegramda gaplashadi, kompyuter yoqilishi bilan o'zi ishga tushadi va kun bo'yi ishlaydi.

Bu fayl **o'rnatuvchi uchun**. Mijoz kompidagi Claude o'qiydigan yo'riqnoma esa `ORNATISH.md` da.

## Mijoz kompida oldindan nima bo'lishi kerak

- Windows 10 yoki 11. Kompyuter kun bo'yi yoqiq va internetga ulangan turadi.
- Mijozning Claude obunasi: Pro kamida, kun bo'yi ko'p ishlatsa Max tavsiya qilinadi.
- Mijozning Telegram akkaunti (telefonida).

## 1. Dasturlarni qo'lda o'rnating

PowerShell'ni oching va birma-bir bajaring. Bor bo'lsa o'tkazib yuboring.

```powershell
winget install --id Git.Git -e
winget install --id OpenJS.NodeJS.LTS -e
winget install --id Python.Python.3.12 -e
powershell -c "irm bun.sh/install.ps1 | iex"
irm https://claude.ai/install.ps1 | iex
```

Hammasi o'rnatilgach PowerShell oynasini yopib, yangisini oching. Shunda yangi dasturlar ko'rinadi.

Tekshirish: `git --version`, `node --version`, `python --version`, `bun --version`, `claude --version` buyruqlarining har biri versiya raqamini chiqarishi kerak.

## 2. Claude'ga kiring

```powershell
cd $env:USERPROFILE
claude
```

Mijozning Claude akkaunti bilan kiring (brauzer ochiladi). Kirgach shu oynada qoling.

## 3. Bitta prompt

`promptlar/ornatish.md` dagi matnni nusxalang, ichidagi havolani shu repo havolasiga almashtiring va Claude'ga yuboring. Qolganini Claude o'zi qiladi. Undan nima so'rasa, javob berasiz:

- Telegram bot tokeni (Claude BotFather'da bot ochishni o'zi tushuntiradi).
- Gemini kaliti, ixtiyoriy. Ovozli xabar uchun kerak.
- Egasining ismi.
- Egasi botga `/start` yozishi kerak, shunda Claude uning Telegram ID'sini o'zi oladi.

## 4. Birinchi ishga tushish

Oxirida Jarvis oynasi ochiladi (pastki panelda, kichraytirilgan holda). **Birinchi marta oynani ochib qarang.** Claude "papkaga ishonasizmi" yoki "ruxsat rejimini qabul qilasizmi" deb so'rasa, tasdiqlang. Bu faqat bir marta bo'ladi.

Keyin egasining Telegramiga Jarvisdan birinchi xabar keladi va tanishuv intervyusi boshlanadi (10-15 daqiqa).

## Yangilash

Yangi versiya chiqqanda mijoz kompidagi Claude'ga `promptlar/yangilash.md` dagi matnni yuborasiz. Kod yangilanadi, egasining miyasi va sozlamalari saqlanib qoladi.

## Jarvis qayerda turadi (mijoz kompida)

- `~/jarvis` — mashina: 24/7 loop, watchdog, skriptlar, sozlama.
- `~/brain` — miya: egasi haqidagi ma'lumot, ish, jurnal.
- `~/jarvis-yasash` — shu repo (yangilash uchun saqlanadi).

Windows Task Scheduler'da 4 ta vazifa: `JarvisStart` (kompga kirganda), `JarvisWatch` (har daqiqa tekshiradi), `JarvisBrifing` (ertalab), `JarvisHisobot` (kechqurun, standart o'chiq).
