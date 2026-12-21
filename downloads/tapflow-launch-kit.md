# ⚡ TapFlow — To‘liq Ishga Tushirish Tizimi (1 + 2 + 3 Variantlar)

> [!TIP]
> **Asosiy tayyor manzillar:**
> - **Jonli Portfolio (TapFlow):** https://maftunbe.github.io (`?lang=uz`, `?lang=ru`, `?lang=en`, `?lang=ky`, `?lang=kk`)
> - **HD Logotip (Instagram / Telegram / YouTube / X uchun):** https://maftunbe.github.io/img/tapflow-logo-hd.png
> - **24/7 Sotuvchi Bot kodi:** [bot.py](file:///home/antigravity/kwork/bots/tapflow-sales-bot/bot.py) · VPS arxiv: [tapflow_sales_bot.zip](file:///home/antigravity/kwork/tapflow_sales_bot.zip)
> - **Mijozlar CRM jadvali (Excel/Sheets):** [tapflow-leads-crm.csv](file:///home/antigravity/kwork/tapflow-leads-crm.csv)

```mermaid
flowchart LR
  IG["Instagram Reels / Post"] -->|"Komment: BOT yoki NARX"| MC["1. ManyChat Avto-DM"]
  YT["YouTube Shorts / X.com"] -->|"Bio Link"| BOT["2. TapFlow 24/7 Sotuvchi Bot"]
  DM["3. Kunlik 10 ta Maqsadli DM"] -->|"Jonli Demo Link"| BOT
  MC -->|"t.me/TapFlow...?start=manychat"| BOT
  BOT -->|"Xizmat + Narx + Raqam"| OWN["Shaxsiy Telegram (@maftunbek_dev)"]
```

---

## QADAM 0: TapFlow Profil Qadoqlash (10 daqiqa)

### Tavsiya etiladigan `@username` variantlari
Instagram, YouTube, X va Telegram kanal uchun bir xil uslubda oling (qaysi biri bo‘sh bo‘lsa):
- `@tapflow.dev` *(eng tavsiya etilgan)*
- `@tapflow.studio`
- `@tapflow.tech`
- Sotuvchi bot uchun: `@TapFlowBot`, `@TapFlowStudioBot` yoki `@TapFlowOrderBot`

### Tayyor Bio matnlari (nusxalab qo‘yish uchun)

**Instagram Bio (O‘zbek + MDH bozori uchun):**
```text
⚡ TapFlow — Biznes uchun Bot, Mini App va Saytlar
🤖 Direct’da mijoz yo‘qotmang — 24/7 avto-buyurtma tizimi
⏱ 2–7 kunda tayyor · Aniq narx · 6 ta jonli demo
👇 Narxni 30 soniyada hisoblang:
t.me/TapFlowStudioBot?start=ig
```

**Instagram Bio (Rus bozori uchun alohida yoki ikki tilli):**
```text
⚡ TapFlow — Telegram-боты, Mini App и Сайты за 2–7 дней
🛍 Каталог, онлайн-запись и оплата прямо в Telegram
🎮 6 живых демо + расчёт цены за 30 сек 👇
t.me/TapFlowStudioBot?start=ig
```

**X (Twitter) & YouTube Bio (Global dollarli mijozlar uchun):**
```text
⚡ TapFlow Studio — Telegram Bots, Mini Apps, Landing Pages & Python Scrapers.
Fixed price (\$60–\$300+) · 2–7 day delivery · Async written workflow.
Try 6 live demos 👉 https://maftunbe.github.io
```

---

## 1-VARIANT: ManyChat — Instagram 5 Daqiqalik Avto-Voronka

> [!IMPORTANT]
> ManyChat ishlashi uchun Instagram profilingizda **Sozlamalar → Akkaunt turi → Professional akkaunt (Creator yoki Business)** yoqilgan bo‘lishi kifoya (bepul, 1 daqiqa vaqt oladi).

### Sozlash ketma-ketligi:
1. `manychat.com` saytiga kiring → **Get Started Free** → **Instagram** ni tanlab, yangi `@tapflow...` profilingizni ulang.
2. Chap menyudan **Automation → New Automation** → **User comments on your post or reel** ni tanlang (**All Posts & Reels**).
3. **Trigger kalit so‘zlar** qatoriga bularni kiriting:
   `BOT, NARX, SAYT, DEMO, БОТ, ЦЕНА, САЙТ, ДЕМО`
4. **Public Auto-Reply in Comments** (komment ostiga avtomatik javob — 3 ta variant kiriting):
   - `Direct’ingizga barcha narxlar va jonli demolarni yubordim! ⚡ Tekshirib ko‘ring 👇`
   - `Tayyor! Lichkangizga (DM) demo va narx kalkulyatorini tashladim 🚀`
   - `Отправил живые демо и цены вам в Директ! Проверьте запросы ⚡`
5. **1-chi Avto-DM xabari (ManyChat ichiga ko‘chirib qo‘ying):**
```text
Salom! ⚡ TapFlow Studio’dan yozayapman.

Biznesingizda buyurtma va navbatlarni 24/7 avtomatlashtiruvchi tizimlarni 2–7 kunda tayyorlab beramiz:

🤖 Telegram Bot (do‘kon / yozilish) — 800 000 so‘mdan (от 5 000 ₽)
🌐 Sotuvchi Sayt / Landing — 1 000 000 so‘mdan (от 7 000 ₽)
📱 Telegram Mini App do‘kon — 3 000 000 so‘mdan (от 25 000 ₽)
📊 Parser va Excel avtomatika — 500 000 so‘mdan (от 3 000 ₽)

Qaysi birining jonli demosini ko‘rmoqchisiz? Pastdagi tugmani bosing 👇
```
6. **ManyChat Xabar ostiga 2 ta URL tugma qo‘shing:**
   - 1-tugma: **`🚀 Narxni hisoblash (Telegram)`** → `https://t.me/TapFlowStudioBot?start=manychat`
   - 2-tugma: **`🎮 6 ta Jonli Demoni ko‘rish`** → `https://maftunbe.github.io/?lang=uz`

---

## 2-VARIANT: 24/7 TapFlow Sotuvchi-Konsultant Botni Yoqish

Siz do‘konda ishda paytingiz mijozlar bilan 3 tilda (`UZ / RU / EN`) gaplashib, tayyor buyurtmani shaxsiy Telegram’ingizga yuboruvchi bot [bots/tapflow-sales-bot/bot.py](file:///home/antigravity/kwork/bots/tapflow-sales-bot/bot.py) faylida tayyor.

### Windows VPS’da 3 daqiqada ishga tushirish:
1. Telegram’da `@BotFather` ga kiring → `/newbot` yozing:
   - Nomi: `TapFlow Studio — Buyurtma va Demo`
   - Username: `TapFlowStudioBot` (yoki `TapFlowOrderBot`)
   - `/setuserpic` buyrug‘i bilan yangi `tapflow-logo-hd.png` logotipni yuklang.
2. [tapflow_sales_bot.zip](file:///home/antigravity/kwork/tapflow_sales_bot.zip) ichidagi `tapflow-sales-bot` papkasini VPS’ingizdagi `C:\Users\Administrator\kwork\bots\tapflow-sales-bot` ga tashlang.
3. `.env.example` nomini `.env` ga o‘zgartirib, `BOT_TOKEN=...` ni yozing.
4. Botni yoqing va unga Telegram’dan `/myid` deb yozing → chiqqan raqamni `.env` dagi `ADMIN_ID=` ga yozing, so‘ng botga `/setup_profile` buyrug‘ini yuboring (bot tavsifi 3 tilda avtomatik to‘ldiriladi!).
5. 24/7 o‘chmaydigan qilish uchun PowerShell’da [install-vps.ps1](file:///home/antigravity/kwork/bots/tapflow-sales-bot/install-vps.ps1) ni ishga tushiring.

### Maxsus kuzatuv havolalari (qaysi tarmoqdan mijoz kelganini bot o‘zi ko‘rsatadi!):
- Instagram bio uchun: `https://t.me/TapFlowStudioBot?start=ig`
- ManyChat avto-DM uchun: `https://t.me/TapFlowStudioBot?start=manychat`
- YouTube Shorts uchun: `https://t.me/TapFlowStudioBot?start=yt`
- X (Twitter) uchun: `https://t.me/TapFlowStudioBot?start=x`
- Statistikani ko‘rish: botga `/stats` va `/leads` deb yozasiz!

---

## 3-VARIANT: Kuniga 15 Daqiqalik Mijoz Topish va 1-Tugmali DM Shablonlar

> [!NOTE]
> Eng oson xarid qiladigan mijozlar — Instagram biosiga **"Yozilish uchun Direct" / "Buyurtma uchun Direct" / "Запись в Директ"** deb yozib qo‘ygan bizneslardir. Ular kechasi va ish vaqtida sekin javob bergani uchun har kuni mijoz yo‘qotadi!

### Qayerdan 1 daqiqada topasiz? (Telefonda qidiruvga yozing)
1. **Google orqali aniq Instagram profillarni topish:**
   - `site:instagram.com "buyurtma uchun direct" "toshkent"`
   - `site:instagram.com "murojaat uchun direct" "salon"`
   - `site:instagram.com "запись в директ" "салон красоты"`
   - `site:instagram.com "для заказа в директ" "шоурум"`
2. **2GIS / Yandex Maps:** Shaharni tanlang → *"Go'zallik saloni"*, *"Barbershop"*, *"Gullar"*, *"O'quv markazi"* → faqat Instagram linki bor, lekin **sayti va boti yo‘q** joylarni [tapflow-leads-crm.csv](file:///home/antigravity/kwork/tapflow-leads-crm.csv) jadvaliga qo‘shing.
3. **X.com qidiruvi (dollarli buyurtmalar):**
   - `"need a telegram bot" -filter:replies`
   - `"telegram mini app developer" -filter:replies`
   - `"scrape to excel" OR "python scraper needed"`

---

### Tayyor Sotuvchi DM Shablonlar (Nusxalang → Ismini qo‘ying → Yuboring)

#### 1. Go‘zallik saloni / Barbershop / Klinika (UZ)
```text
Assalomu alaykum! Sahifangizdagi ishlarni ko‘rib chiqdim — juda sifatli ekan 👏
Qarasam, yozilish hali ham Direct/telefon orqali ekan. Ko‘p mijoz kechqurun narx va bo‘sh vaqt so‘rashga tortinib chiqib ketadi.

Biz TapFlow studiyasida aynan salonlar uchun 30 soniyada onlayn yoziladigan sayt + Telegram bildirishnoma tizimini tayyorlaganmiz. Tayyor jonli namunani bosib ko‘ring:
👉 https://maftunbe.github.io/salon/?lang=uz

Yoqsa, 3 kunda sizning xizmat va ustalaringizga moslab beramiz (to‘lov ish bitgach tekshirib olinadi). Narxini tashlab beraymi?
```

#### 2. Kiyim / Kosmetika / Gullar / Texnika do‘koni (UZ)
```text
Assalomu alaykum! Do‘koningiz assortimenti zo‘r ekan 🔥
Direct’da har bir mijozga alohida narx va rasm tashlab o‘tirmaslik uchun Telegram ichida ochiladigan tayyor Mini App va Do‘kon-bot qilib beramiz — mijoz o‘zi savatga solib buyurtma beradi, sizga tayyor chek tushadi.

Telefoningizda hozir bosib sinab ko‘ring (jonli ishlayapti):
👉 https://maftunbe.github.io/miniapp/?lang=uz

Do‘koningiz uchun 3–5 kunda ishga tushirib berish shartlarini yuboraymi?
```

#### 3. Салоны красоты / Услуги / Магазины (RU)
```text
Здравствуйте! Увидел ваш профиль — отличные работы, но заметил, что запись идёт вручную через Директ. Из-за ожидания ответа вечером теряется до 30% заявок.

Мы в студии TapFlow делаем Telegram-ботов записи и быстрые сайты за 3–4 дня (от 5 000 ₽ под ключ, без абонентской платы конструкторам). Клиент сам выбирает услугу и слот за 30 секунд, а вам в Telegram сразу падает заявка.

Посмотрите живое демо (можно нажать и протестировать):
👉 https://maftunbe.github.io/salon/?lang=ru

Прислать расчёт под ваши услуги?
```

#### 4. X.com / Reddit / Global Outreach (EN)
```text
Hey! Saw you're looking for a Telegram bot / Mini App build.
I run TapFlow Studio — we ship production Python/aiogram bots, Telegram Mini Apps, and scrapers in 3–5 days at fixed prices (from \$150, async written updates, full source code included).

You can test 6 live working demos right here:
👉 https://maftunbe.github.io

Happy to share a fixed quote & timeline if you send 2–3 lines on the flow you need!
```

---

### E’tirozlarga 10 soniyalik javoblar (Yozma savdo shablonlari)

* **Mijoz: "Narxi qancha?"**
  > "Oddiy buyurtma/yozilish Telegram boti — **800 000 so‘m** (3–4 kunda tayyor), sotuvchi Landing sayt — **1 000 000 so‘m**, to‘liq ichki Mini App do‘kon — **3 000 000 so‘m**. Oylik abonent to‘lovi yo‘q, kod to‘liq o‘zingizda qoladi. Sizga qaysi biri qulayroq — botmi yoki sayt?"
* **Mijoz: "Qimmat ekan / Arzonroq qiling"**
  > "Tushunaman! Keling, boshlanishiga qimmat Mini App emas, eng kerakli funksiyali **ixcham buyurtma botidan (800 000 so‘m)** boshlaymiz. Kuniga bittagina qo‘shimcha mijoz olib kelsa ham 1 haftada o‘zini to‘liq oqlaydi. Keyin savdo oshganda kengaytiramiz. Boshlaymizmi?"
* **Mijoz: "Qo‘ng‘iroqlashib gaplashaylik"**
  > "Men hozir ish jarayonidaman, barcha tafsilotlar va kelishuvlar yo‘qolib ketmasligi uchun **faqat yozma shaklda** ishlayman — shunda sizga ham har bir bosqichni jonli demo va ekran videosi bilan ko‘rsatib boraman. Qaysi xizmatlaringizni botga kiritish kerakligini 2 qator yozib yuborsangiz, bugunoq strukturani tayyorlab tashlayman!"
