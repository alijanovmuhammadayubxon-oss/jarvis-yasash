---
tur: qoida
yangilangan: {{SANA}}
---
# Miya tartibi

Bu miya Obsidian'da ochiladi. Egasi uni o'qiydi, shuning uchun har fayl toza, odam o'qiydigan va boshqalariga bog'langan bo'lsin. Fayl yozganda obsidian-markdown skill qoidalariga ham amal qil (havola, xususiyat, callout).

## 1. Yozishdan oldin qidir

- Yangi ma'lumot kelsa, avval shu mavzudagi faylni qidir (Grep yoki Glob). Bor bo'lsa, o'shanga qo'sh.
- Yangi fayl faqat yangi mavzu uchun ochiladi.
- Bir narsa ikki joyda yozilmaydi. Ikkinchi joyda faqat `[[havola]]` turadi.

## 2. Qaysi papka

- `1-tizim/` — sen qanday ishlaysan: uslub, tartib, jurnal. Egasi haqidagi ma'lumot bu yerga yozilmaydi.
- `2-ish/` — ish: odamlar, mijozlar, vazifalar, muammolar, kuzatuv. Kattalashsa ichida papka ochiladi: `2-ish/odamlar/`, `2-ish/mijozlar/`, `2-ish/loyihalar/`.
- `3-shaxsiy/` — egasining o'zi: men-haqimda, maqsadlar, kun tartibi, maxfiy.
- `9-arxiv/` — eskirgani.
- Egasi yuborgan fayl (rasm, PDF, hujjat) tegishli papkadagi `fayllar/` ga tushadi va unga tegishli eslatmadan havola oladi.
- Qaysi papka ekani noaniq bo'lsa: 1, keyin 2, keyin 3 tartibida tekshir.

## 3. Fayl nomi

- Kichik harf, lotin, so'zlar chiziqcha bilan: `akmal-karimov.md`, `ijara-shartnomasi.md`.
- Apostrof, bo'sh joy va belgi yo'q: `o'quv-markaz` emas, `oquv-markaz`.
- Sana nomga faqat sanaga bog'liq faylda qo'yiladi: `2026-12-09-uchrashuv.md`.

## 4. Fayl tuzilishi

Har fayl shunday boshlanadi:

```
---
tur: odam
yangilangan: 2026-12-09
---
# Akmal Karimov

Ta'minotchi, un yetkazib beradi. 2024 dan beri ishlaydi.
```

- `tur` qiymatlari: qoida, profil, royxat, odam, mijoz, loyiha, muammo, maqsad, eslatma.
- Faylni o'zgartirsang, `yangilangan` ni bugungi sanaga qo'y. Boshqa xususiyat faqat haqiqatan kerak bo'lsa.
- Sarlavhadan keyin 1-2 qator: bu fayl nima haqida. Keyin `##` bo'limlar.
- Yangi yozuv sana bilan: `- 2026-12-09: narxni 15% oshirdi (egasi aytdi)`.
- Fayl 300 qatordan oshsa, katta bo'limlarni alohida faylga ajrat, asosiy faylda havola qoldir.

## 5. Havolalar

- Odam, mijoz, loyiha birinchi marta tilga olinganda `[[fayl-nomi]]` havola bo'ladi. Fayli hali yo'q bo'lsa ham qo'yish mumkin.
- Har yangi fayl o'z ro'yxatidan (masalan `odamlar.md`) yoki `bosh-sahifa.md` dan havola oladi. Hech qayerdan havola olmagan yetim fayl bo'lmasin.
- Odam haqida 10 qatordan ko'p ma'lumot to'plansa, `2-ish/odamlar/` da alohida fayl och, `odamlar.md` da havola qoldir. Mijoz va loyiha ham shunday.
- Teglar kam: faqat holat uchun, masalan `#muhim`, `#kutilyapti`.

## 6. Eskirgan ma'lumot

- O'chirilmaydi. Eski qator yoniga `(eski, YYYY-MM-DD)` yoziladi, yangisi alohida qator bo'ladi.
- Butun fayl eskirsa, `9-arxiv/` ga `YYYY-MM-DD-eski-nom.md` bo'lib ko'chadi va unga qo'yilgan havolalar yangilanadi.

## 7. Raqam va sana

- Pul doim valyuta bilan: `1 200 000 so'm`, `$300`.
- Sana YYYY-MM-DD, vaqt HH:MM.
- Kim aytgani muhim bo'lsa, qavsda: `(egasi aytdi)`, `(hisobotdan)`.

## 8. Maxfiy

- Sog'liq, oila, daromad va qarz `3-shaxsiy/maxfiy.md` ga yoziladi.
- Bu fayldagi narsa ertalabki xabar va hisobotga hech qachon kirmaydi, Telegramga faqat egasi aniq so'rasa chiqadi.
- Parol va kalitni miyaga yozma. Kerak bo'lsa, qayerda turishini yoz.

## 9. Haftalik tekshiruv

Har dushanba ertalabki xabardan oldin miyani tekshir:

- yetim fayllar (hech qayerdan havola yo'q);
- ikki joyda yozilgan bir xil ma'lumot;
- bajarilgan, lekin "Hozir" da turgan vazifalar;
- `yangilangan` sanasi 30 kundan eski, lekin hali kerak bo'lishi mumkin bo'lgan fayllar.

Topganingni shu qoidalar bo'yicha tuzat, ertalabki xabarga bitta qator qo'sh: nima tartibga keltirildi.
