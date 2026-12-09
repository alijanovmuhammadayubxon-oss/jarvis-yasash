# Ovoz — qanday ishlaydi va qanday ulanadi

Bu fayl ham usta uchun, ham Jarvisning o'zi uchun. Egasi ovozni keyinroq yoqmoqchi bo'lsa, Jarvis shu fayl bo'yicha o'zi ulaydi.

## Qisqacha

Egasi Telegramda ovozli xabar yuboradi. Jarvis uni matnga aylantirib, oddiy yozilgan xabardek bajaradi. Egasi xohlasa, Jarvis ovoz bilan ham javob beradi.

Ikkala yo'nalishni ham Google'ning Gemini sun'iy intellekti qiladi. Buning uchun bitta Gemini kaliti kerak. Kalit bo'lmasa, Jarvis faqat yozma ishlaydi, boshqa hamma narsa ishlayveradi.

## Ovozli xabar matnga qanday aylanadi

1. Egasi Telegramda ovozli xabar yuboradi.
2. Telegram plagini Jarvisga "ovozli xabar keldi" deydi. Jarvis faylni yuklab oladi (`download_attachment`), u `.oga` formatda bo'ladi.
3. Jarvis `ovoz.py <fayl>` ni ishga tushiradi. Skript faylni Gemini'ga yuboradi va "so'zma-so'z matnga o'gir" deydi. Gemini qaysi tilda gapirilgan bo'lsa, o'sha tilda yozadi: o'zbek, rus, ingliz yoki aralash.
4. Chiqqan matn bo'yicha Jarvis ishlaydi va javobining boshida nimani eshitganini bir qatorda aytadi. Noto'g'ri eshitgan bo'lsa, egasi darrov tuzatadi.

## Ovozli javob qanday yasaladi

1. Egasi "ovoz bilan javob ber" deydi yoki tanishuvda shunday kelishilgan bo'ladi.
2. Jarvis `nutq.py "<matn>"` ni ishga tushiradi. Gemini matnni ovozga aylantiradi (standart ovoz: Kore).
3. Gemini xom ovoz (WAV) qaytaradi. Telegram ovozli xabari faqat OGG/Opus formatni qabul qiladi, shuning uchun skript uni ffmpeg bilan `.ogg` ga o'giradi.
4. Jarvis `.ogg` faylni `reply` orqali yuboradi.

ffmpeg o'rnatilmagan bo'lsa, javob `.wav` fayl bo'lib boradi: eshitsa bo'ladi, lekin ovozli xabar ko'rinishida emas.

Fayllar `~/jarvis/tmp/` ga tushadi, 2 kundan eskilari o'zi o'chadi.

## Nima kerak

- **Gemini kaliti.** https://aistudio.google.com/apikey sahifasida egasining Google akkaunti bilan "Create API key". Kichik hajmda bepul, ko'p ishlatilsa Google o'zi to'lov so'raydi. Kalit egasining nomida bo'ladi, xarajat ham uniki.
- **ffmpeg.** `winget install --id Gyan.FFmpeg -e`. Faqat ovozli javob uchun kerak.
- Qo'shimcha Python kutubxona kerak emas: ikkala skript faqat standart kutubxonada yozilgan.

## Keyin ulash (Jarvis o'zi qiladi)

Egasi Telegramda Gemini kalitini yuborsa yoki "ovozni yoq" desa:

1. Kalit bo'lmasa, egasiga yuqoridagi "Gemini kaliti" bandini oddiy so'z bilan tushuntir va kalitni yuborishini so'ra.
2. Kalitni `~/jarvis/.env` ga yoz: `GEMINI_API_KEY=<kalit>` qatori. Boshqa qatorlarga tegma. Kalitni javobda takrorlama.
3. Kalit yozilgan xabarni egasidan o'chirib qo'yishini so'ra (chatda ochiq turmasin).
4. Sinov: `nutq.py "Ovoz ulandi."` → chiqqan faylni egasiga yubor. Keyin egasidan qisqa ovozli xabar yuborishini so'ra va `ovoz.py` bilan o'qi.
5. Ikkalasi ishlasa: "Ovoz ulandi" de. Xato bo'lsa, pastdagi jadvalga qara.

## Xatolar

| Skript nima deydi | Sababi | Nima qilinadi |
|---|---|---|
| `GEMINI_API_KEY yo'q` | `.env` da kalit yo'q | "Keyin ulash" bo'limi |
| `400`/`403` va "API key" | kalit noto'g'ri yoki o'chirilgan | egasidan yangi kalit so'ra |
| `429` | Gemini limiti tugadi | bir oz kutib qayta urin; tez-tez bo'lsa egasiga ayt |
| `404` | model nomi eskirgan | skript o'zi keyingi modelga o'tadi; hammasi 404 bo'lsa `.env` ga yangi `GEMINI_MODEL` yoz |
| javob `.wav` bo'lib chiqdi | ffmpeg yo'q | `winget install --id Gyan.FFmpeg -e` (o'rnatish tasdiq bilan) |

## Sozlash (ixtiyoriy, `~/jarvis/.env`)

- `GEMINI_MODEL` — matnga aylantiruvchi model.
- `GEMINI_TTS_MODEL` — ovoz yasovchi model.
- `GEMINI_TTS_VOICE` — ovoz nomi (masalan Kore, Puck, Charon). Egasi boshqa ovoz so'rasa, shu yerda almashtiriladi.

## Terminalda ovoz

Tanishuv terminalda o'tadi va u yerda ovozli xabar yo'q: egasi yozadi yoki usta uning gapini yozib beradi. Ovoz faqat Telegramda ishlaydi.
