"""
TapFlow 24/7 Sales & Consultant Bot
-----------------------------------
Zero-API-cost automated sales funnel for TapFlow (https://maftunbe.github.io).
- Tracks traffic source via deep links: /start ig, /start manychat, /start yt, /start x, /start tg
- Supports 3 languages + regional pricing: UZ (so'm), RU (₽), EN ($)
- Interactive 4-step project estimator & lead capture -> SQLite (leads.db) -> instant owner alert
- Smart keyword responder for free-text questions (price, demo, timing, objections)
- Owner commands: /myid, /leads, /stats, /setup_profile
"""
import asyncio
import html
import logging
import os
import re
import sqlite3
from datetime import datetime
from pathlib import Path

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    BotCommand,
    CallbackQuery,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv

BASE = Path(__file__).parent
load_dotenv(BASE / ".env")
TOKEN = (os.getenv("BOT_TOKEN") or os.getenv("TAPFLOW_BOT_TOKEN") or "").strip()
ADMIN_ID = int((os.getenv("ADMIN_ID") or "0").strip() or 0)
OWNER_HANDLE = (os.getenv("OWNER_HANDLE") or "@maftunbek_dev").strip()
PORTFOLIO_URL = (os.getenv("PORTFOLIO_URL") or "https://maftunbe.github.io").strip()
DB_PATH = BASE / "leads.db"

SERVICES = {
    "bot": {
        "icon": "🤖",
        "name": {
            "uz": "Telegram Bot (Do'kon / Yozilish / CRM)",
            "ru": "Telegram-бот (Магазин / Запись / CRM)",
            "en": "Telegram Bot (Shop / Booking / CRM)",
        },
        "price": {"uz": "800 000 so'mdan", "ru": "от 5 000 ₽", "en": "from $150"},
        "time": {"uz": "3–5 kun", "ru": "3–5 дней", "en": "3–5 days"},
        "demo_label": {
            "uz": "🎮 Do'kon va Yozilish bot demosi",
            "ru": "🎮 Демо бота магазина и записи",
            "en": "🎮 Try Shop & Booking Bot Demo",
        },
        "demo_url": f"{PORTFOLIO_URL}/bot-demo/?bot=shop",
        "tg_demo": "https://t.me/MaftunbekShopBot",
    },
    "miniapp": {
        "icon": "📱",
        "name": {
            "uz": "Telegram Mini App (Ichki Web-do'kon)",
            "ru": "Telegram Mini App (Встроенный магазин)",
            "en": "Telegram Mini App (In-app Storefront)",
        },
        "price": {"uz": "3 000 000 so'mdan", "ru": "от 25 000 ₽", "en": "from $300"},
        "time": {"uz": "5–7 kun", "ru": "5–7 дней", "en": "5–7 days"},
        "demo_label": {
            "uz": "📱 Mini App demoni ochish",
            "ru": "📱 Открыть демо Mini App",
            "en": "📱 Open Live Mini App Demo",
        },
        "demo_url": f"{PORTFOLIO_URL}/miniapp/",
        "tg_demo": "https://t.me/MaftunbekAIBot",
    },
    "landing": {
        "icon": "🌐",
        "name": {
            "uz": "Sotuvchi Sayt / Landing Page",
            "ru": "Продающий сайт / Лендинг",
            "en": "High-Converting Landing Page",
        },
        "price": {"uz": "1 000 000 so'mdan", "ru": "от 7 000 ₽", "en": "from $120"},
        "time": {"uz": "2–4 kun", "ru": "2–4 дня", "en": "2–4 days"},
        "demo_label": {
            "uz": "🌐 Go'zallik saloni sayt demosi",
            "ru": "🌐 Демо сайта салона красоты",
            "en": "🌐 Open Salon Landing Demo",
        },
        "demo_url": f"{PORTFOLIO_URL}/salon/",
        "tg_demo": "",
    },
    "autopost": {
        "icon": "📣",
        "name": {
            "uz": "Kanal Avto-posting Bot",
            "ru": "Бот автопостинга в канал",
            "en": "Channel Auto-Posting Bot",
        },
        "price": {"uz": "1 000 000 so'mdan", "ru": "от 8 000 ₽", "en": "from $100"},
        "time": {"uz": "2–3 kun", "ru": "2–3 дня", "en": "2–3 days"},
        "demo_label": {
            "uz": "📣 Jonli avto-kanalni ko'rish",
            "ru": "📣 Посмотреть живой авто-канал",
            "en": "📣 View Live Auto-Channel",
        },
        "demo_url": "https://t.me/maftunbek_demo",
        "tg_demo": "",
    },
    "scraper": {
        "icon": "📊",
        "name": {
            "uz": "Parser + Excel / Google Sheets avtomatika",
            "ru": "Парсер + автоматизация Excel / Таблиц",
            "en": "Web Scraper + Excel / Sheets Automation",
        },
        "price": {"uz": "500 000 so'mdan", "ru": "от 3 000 ₽", "en": "from $60"},
        "time": {"uz": "1–3 kun", "ru": "1–3 дня", "en": "1–3 days"},
        "demo_label": {
            "uz": "📊 Parser & Excel demoni ko'rish",
            "ru": "📊 Открыть демо парсера и Excel",
            "en": "📊 Open Scraper & Excel Demo",
        },
        "demo_url": f"{PORTFOLIO_URL}/scraper/",
        "tg_demo": "",
    },
}

ADDONS = {
    "hosting": {
        "uz": "☁️ 24/7 Serverda hosting",
        "ru": "☁️ Хостинг 24/7 на сервере",
        "en": "☁️ 24/7 Managed VPS Hosting",
    },
    "payments": {
        "uz": "💳 To'lov tizimi (Click/Payme/Karta)",
        "ru": "💳 Онлайн-оплата (Карты / СБП)",
        "en": "💳 Online Payments Integration",
    },
    "multilang": {
        "uz": "🌐 Ko'p tilli interfeys (UZ/RU/EN)",
        "ru": "🌐 Мультиязычность (RU/UZ/EN)",
        "en": "🌐 Multi-language UI (EN/RU/UZ)",
    },
    "sheets": {
        "uz": "📊 Excel / Google Sheets eksport",
        "ru": "📊 Выгрузка в Excel / Google Sheets",
        "en": "📊 Excel / Google Sheets Sync",
    },
}

T = {
    "choose_lang": (
        "⚡ <b>TapFlow Studio</b>\n\n"
        "Tilni tanlang / Выберите язык / Choose language:"
    ),
    "welcome": {
        "uz": (
            "⚡ <b>TapFlow Studio</b> ga xush kelibsiz!\n\n"
            "Biz biznesingiz uchun 24/7 buyurtma olib keladigan <b>Telegram botlar, Mini App do'konlar, "
            "sotuvchi saytlar va avtomatlashtirish</b> tizimlarini 2–7 kunda tayyorlab beramiz.\n\n"
            "👇 Quyidagi bo'limlardan birini tanlang yoki savolingizni yozib qoldiring:"
        ),
        "ru": (
            "⚡ Добро пожаловать в <b>TapFlow Studio</b>!\n\n"
            "Разрабатываем <b>Telegram-ботов, Mini App магазины, продающие лендинги и парсеры</b> "
            "под ключ за 2–7 дней с фиксированной ценой.\n\n"
            "👇 Выберите нужный раздел в меню или напишите свой вопрос:"
        ),
        "en": (
            "⚡ Welcome to <b>TapFlow Studio</b>!\n\n"
            "We build high-converting <b>Telegram Bots, Mini App Storefronts, Landing Pages, "
            "and Python Automations</b> in 2–7 days at fixed prices.\n\n"
            "👇 Pick an option below or type your question:"
        ),
    },
    "m_calc": {"uz": "🚀 Narx hisoblash / Buyurtma", "ru": "🚀 Рассчитать проект", "en": "🚀 Estimate & Order"},
    "m_demos": {"uz": "🎮 Jonli demolar (6 ta)", "ru": "🎮 Живые демо (6 шт.)", "en": "🎮 Live Demos (6)"},
    "m_prices": {"uz": "💰 Narxlar va muddatlar", "ru": "💰 Цены и сроки", "en": "💰 Pricing & Delivery"},
    "m_faq": {"uz": "❓ Ko'p so'raladigan savollar", "ru": "❓ Частые вопросы", "en": "❓ FAQ & Guarantees"},
    "m_human": {"uz": "💬 Mutaxassisga yozish", "ru": "💬 Написать напрямую", "en": "💬 Direct Contact"},
    "m_lang": {"uz": "🌐 Tilni o'zgartirish", "ru": "🌐 Сменить язык", "en": "🌐 Language"},
    "pick_service": {
        "uz": "1️⃣ <b>Qaysi xizmat biznesingizga kerak?</b>\nKerakli yo'nalishni bosing:",
        "ru": "1️⃣ <b>Что нужно для вашего бизнеса?</b>\nВыберите направление:",
        "en": "1️⃣ <b>What would you like to build?</b>\nSelect a service:",
    },
    "pick_addons": {
        "uz": (
            "✅ Tanlandi: <b>{srv}</b>\n"
            "💰 Boshlang'ich narx: <b>{price}</b> · ⏱ Muddat: <b>{time}</b>\n\n"
            "2️⃣ <b>Qo'shimcha imkoniyatlar kerakmi?</b> (belgilang va «Davom etish» ni bosing):"
        ),
        "ru": (
            "✅ Выбрано: <b>{srv}</b>\n"
            "💰 Базовая цена: <b>{price}</b> · ⏱ Срок: <b>{time}</b>\n\n"
            "2️⃣ <b>Нужны ли дополнительные опции?</b> (отметьте и нажмите «Далее»):"
        ),
        "en": (
            "✅ Selected: <b>{srv}</b>\n"
            "💰 Starting price: <b>{price}</b> · ⏱ Delivery: <b>{time}</b>\n\n"
            "2️⃣ <b>Select any optional add-ons</b>, then tap Continue:"
        ),
    },
    "continue": {"uz": "➡️ Davom etish", "ru": "➡️ Далее", "en": "➡️ Continue"},
    "ask_brief": {
        "uz": (
            "3️⃣ <b>Biznesingiz yoki vazifa haqida 1–2 jumla yozing</b>\n"
            "<i>(Masalan: «Go'zallik saloni uchun onlayn yozilish boti» yoki «Kiyim do'koni katalogi»)</i>:"
        ),
        "ru": (
            "3️⃣ <b>Коротко опишите ваш бизнес или задачу (1–2 предложения)</b>\n"
            "<i>(Например: «Бот записи для барбершопа» или «Mini App магазин одежды»)</i>:"
        ),
        "en": (
            "3️⃣ <b>Briefly describe your business or project in 1–2 lines</b>\n"
            "<i>(e.g., 'Booking bot for a dental clinic' or 'Mini App catalog for cosmetics')</i>:"
        ),
    },
    "skip_btn": {"uz": "⏭ O'tkazib yuborish", "ru": "⏭ Пропустить", "en": "⏭ Skip"},
    "ask_contact": {
        "uz": (
            "4️⃣ <b>Oxirgi qadam!</b> Siz bilan bog'lanish uchun pastdagi tugma orqali "
            "raqamingizni yuboring yoki telefon / Telegram <code>@username</code> yozing:"
        ),
        "ru": (
            "4️⃣ <b>Последний шаг!</b> Нажмите кнопку ниже, чтобы поделиться номером, "
            "или напишите свой телефон / Telegram <code>@username</code>:"
        ),
        "en": (
            "4️⃣ <b>Final step!</b> Tap the button below to share your phone number, "
            "or type your phone / Telegram <code>@username</code>:"
        ),
    },
    "share_phone": {"uz": "📱 Telefon raqamni yuborish", "ru": "📱 Отправить номер телефона", "en": "📱 Share phone number"},
    "cancel_btn": {"uz": "❌ Bekor qilish", "ru": "❌ Отмена", "en": "❌ Cancel"},
    "cancelled": {
        "uz": "So'rov bekor qilindi. Istalgan vaqt menyudan qayta boshlashingiz mumkin 👇",
        "ru": "Заявка отменена. Вы можете начать заново в любой момент 👇",
        "en": "Cancelled. You can restart anytime from the menu below 👇",
    },
    "lead_done": {
        "uz": (
            "🎉 <b>Arizangiz #{id} qabul qilindi!</b>\n\n"
            "📌 Xizmat: <b>{srv}</b> ({price})\n"
            "🧩 Qo'shimcha: {addons}\n\n"
            "✍️ <b>Qanday ishlaymiz:</b> barcha muloqot aniq va tez <b>yozma shaklda</b> (qo'ng'iroqlarsiz) olib boriladi. "
            "Tez orada loyihangiz bo'yicha aniq reja va yakuniy narx bilan yozamiz!\n\n"
            "🔗 Portfolio: {url}\n"
            "👤 Shoshilinch savol bo'lsa: {owner}"
        ),
        "ru": (
            "🎉 <b>Заявка #{id} принята!</b>\n\n"
            "📌 Услуга: <b>{srv}</b> ({price})\n"
            "🧩 Опции: {addons}\n\n"
            "✍️ <b>Как мы работаем:</b> вся коммуникация ведётся быстро и чётко <b>в письменном виде</b> "
            "(без долгих созвонов — с видео- и живыми демо). Скоро напишем вам с готовым планом и точной сметой!\n\n"
            "🔗 Портфолио: {url}\n"
            "👤 Прямой контакт: {owner}"
        ),
        "en": (
            "🎉 <b>Request #{id} received!</b>\n\n"
            "📌 Service: <b>{srv}</b> ({price})\n"
            "🧩 Add-ons: {addons}\n\n"
            "✍️ <b>How we work:</b> clear, async <b>written communication</b> with live demos and screen recordings "
            "(no long calls needed). We'll message you shortly with a fixed quote and timeline!\n\n"
            "🔗 Portfolio: {url}\n"
            "👤 Direct contact: {owner}"
        ),
    },
    "demos_text": {
        "uz": (
            "🎮 <b>TapFlow jonli namunalari (6 ta ishlab turgan loyiha)</b>\n\n"
            "Quruq va'da emas — hozirning o'zida kirib bosib ko'rishingiz mumkin:\n"
            "• <b>Do'kon bot:</b> @MaftunbekShopBot\n"
            "• <b>Onlayn yozilish bot:</b> @MaftunbekBookingBot\n"
            "• <b>Mini App do'kon:</b> @MaftunbekAIBot\n"
            "• <b>Avto-posting kanal:</b> @maftunbek_demo\n\n"
            "👇 Yoki brauzerda barcha demolarni ochib ko'ring:"
        ),
        "ru": (
            "🎮 <b>Живые демо TapFlow (6 работающих проектов)</b>\n\n"
            "Всё можно протестировать прямо сейчас:\n"
            "• <b>Бот-магазин:</b> @MaftunbekShopBot\n"
            "• <b>Бот онлайн-записи:</b> @MaftunbekBookingBot\n"
            "• <b>Mini App магазин:</b> @MaftunbekAIBot\n"
            "• <b>Автопостинг-канал:</b> @maftunbek_demo\n\n"
            "👇 Откройте интерактивные демо прямо в браузере:"
        ),
        "en": (
            "🎮 <b>TapFlow Live Demos (6 Real Working Projects)</b>\n\n"
            "Test everything yourself right now:\n"
            "• <b>Shop Bot:</b> @MaftunbekShopBot\n"
            "• <b>Booking Bot:</b> @MaftunbekBookingBot\n"
            "• <b>Mini App Store:</b> @MaftunbekAIBot\n"
            "• <b>Auto-Post Channel:</b> @maftunbek_demo\n\n"
            "👇 Or try the interactive web demos below:"
        ),
    },
    "faq_text": {
        "uz": (
            "❓ <b>Ko'p beriladigan savollar va kafolatlar</b>\n\n"
            "<b>1. To'lov qanday bo'ladi? Aldanib qolmaymanmi?</b>\n"
            "→ Avval sizga ishlayotgan demoni ko'rsatamiz. To'lov 2 qismda (50% boshlashda, 50% tayyor ishni tekshirib olganingizdan keyin). Uzcard / Humo / Click / Payme / Visa qabul qilinadi.\n\n"
            "<b>2. Bot 24/7 ishlashi uchun kompyuterim yoqiq turishi kerakmi?</b>\n"
            "→ Yo'q! Botingizni o'zimizning 24/7 serverimizga (VPS) joylab beramiz yoki sizning serveringizga o'rnatib, to'liq kodni topshiramiz.\n\n"
            "<b>3. Narx nega agentliklardan 2–3 barobar arzon?</b>\n"
            "→ Bizda tayyor sinovdan o'tgan modullar bor va ortiqcha ofis/menejer xarajatlari yo'q — to'g'ridan-to'g'ri dasturchi bilan yozma ishlaysiz.\n\n"
            "<b>4. Keyinchalik o'zgartirish kerak bo'lsa-chi?</b>\n"
            "→ Topshirilgandan keyin 14 kun bepul texnik qo'llab-quvvatlash va toza manba kodi sizda qoladi."
        ),
        "ru": (
            "❓ <b>Частые вопросы и гарантии</b>\n\n"
            "<b>1. Как происходит оплата?</b>\n"
            "→ Поэтапно: 50% старт, 50% после того, как вы лично протестируете готовый проект. Цена фиксируется до старта.\n\n"
            "<b>2. Где будет работать бот 24/7?</b>\n"
            "→ Можем разместить на нашем надёжном VPS 24/7 или развернуть на вашем сервере с передачей всего исходного кода.\n\n"
            "<b>3. Нужны ли долгие созвоны?</b>\n"
            "→ Нет, экономим ваше время: работаем асинхронно в переписке, каждый этап показываем живым демо или записью экрана.\n\n"
            "<b>4. Есть ли гарантия после сдачи?</b>\n"
            "→ Да, 14 дней бесплатной поддержки и правок по ТЗ + весь исходный код остаётся у вас."
        ),
        "en": (
            "❓ <b>FAQ & Guarantees</b>\n\n"
            "<b>1. How do payments work?</b>\n"
            "→ 50% upfront, 50% only after you test and approve the finished working system. Fixed pricing agreed upfront (Visa / Crypto / Card).\n\n"
            "<b>2. Where does the bot run 24/7?</b>\n"
            "→ We can host it on our 24/7 VPS or deploy to yours — 100% of the clean source code belongs to you.\n\n"
            "<b>3. Do we need phone/video calls?</b>\n"
            "→ No meetings needed! Everything is handled via fast async written chat with live testable links and screen demos.\n\n"
            "<b>4. Post-launch support?</b>\n"
            "→ 14 days of free bug-fix warranty and full documentation included."
        ),
    },
    "human_text": {
        "uz": (
            "💬 <b>To'g'ridan-to'g'ri muloqot</b>\n\n"
            "Loyihangiz nostandart bo'lsa yoki darhol shaxsiy lichkada yozishmoqchi bo'lsangiz:\n"
            "👉 <b>{owner}</b>\n"
            "🌐 Barcha ishlarimiz: {url}\n\n"
            "<i>Yoki pastdagi «🚀 Narx hisoblash» tugmasini bossangiz, 30 soniyada tayyor texnik topshiriq yig'ib beraman!</i>"
        ),
        "ru": (
            "💬 <b>Прямая связь со студией TapFlow</b>\n\n"
            "Для обсуждения нестандартной задачи напишите напрямую:\n"
            "👉 <b>{owner}</b>\n"
            "🌐 Портфолио и демо: {url}\n\n"
            "<i>Или нажмите «🚀 Рассчитать проект», чтобы за 30 секунд собрать готовый бриф!</i>"
        ),
        "en": (
            "💬 <b>Direct Contact — TapFlow Studio</b>\n\n"
            "Have a custom project? Message us directly on Telegram:\n"
            "👉 <b>{owner}</b>\n"
            "🌐 Full portfolio: {url}\n\n"
            "<i>Or tap '🚀 Estimate & Order' below to build your brief in 30 seconds!</i>"
        ),
    },
}


class LeadForm(StatesGroup):
    addons = State()
    brief = State()
    contact = State()


def db() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH)
    con.execute(
        """CREATE TABLE IF NOT EXISTS users(
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            full_name TEXT,
            lang TEXT DEFAULT 'uz',
            source TEXT DEFAULT 'direct',
            first_seen TEXT
        )"""
    )
    con.execute(
        """CREATE TABLE IF NOT EXISTS leads(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            full_name TEXT,
            lang TEXT,
            source TEXT,
            service TEXT,
            price TEXT,
            addons TEXT,
            brief TEXT,
            contact TEXT,
            created TEXT
        )"""
    )
    con.execute(
        """CREATE TABLE IF NOT EXISTS settings(
            key TEXT PRIMARY KEY,
            val TEXT
        )"""
    )
    return con


def get_admin_ids() -> set[int]:
    ids: set[int] = {ADMIN_ID} if ADMIN_ID else set()
    with db() as con:
        row = con.execute("SELECT val FROM settings WHERE key='owner_id'").fetchone()
        if row and row[0].isdigit():
            ids.add(int(row[0]))
    return ids


def is_admin(uid: int, username: str = "") -> bool:
    if username and username.lower() == OWNER_HANDLE.lstrip("@").lower():
        with db() as con:
            con.execute("INSERT OR REPLACE INTO settings(key, val) VALUES('owner_id', ?)", (str(uid),))
        return True
    return uid in get_admin_ids()


def upsert_user(uid: int, username: str, full_name: str, source: str = "", lang: str = ""):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    if username and username.lower() == OWNER_HANDLE.lstrip("@").lower():
        with db() as con:
            con.execute("INSERT OR REPLACE INTO settings(key, val) VALUES('owner_id', ?)", (str(uid),))
    with db() as con:
        row = con.execute("SELECT lang, source FROM users WHERE user_id=?", (uid,)).fetchone()
        if not row:
            con.execute(
                "INSERT INTO users(user_id, username, full_name, lang, source, first_seen) VALUES(?,?,?,?,?,?)",
                (uid, username or "", full_name or "", lang or "uz", source or "direct", now),
            )
        else:
            new_lang = lang or row[0] or "uz"
            new_src = row[1] if (row[1] and row[1] != "direct") else (source or row[1] or "direct")
            con.execute(
                "UPDATE users SET username=?, full_name=?, lang=?, source=? WHERE user_id=?",
                (username or "", full_name or "", new_lang, new_src, uid),
            )


def get_user_meta(uid: int) -> tuple[str, str]:
    with db() as con:
        row = con.execute("SELECT lang, source FROM users WHERE user_id=?", (uid,)).fetchone()
    return (row[0], row[1]) if row else ("uz", "direct")


def lang_of(uid: int) -> str:
    return get_user_meta(uid)[0]


def tr(key: str, lang: str, **kw) -> str:
    val = T[key]
    s = val if isinstance(val, str) else val.get(lang, val["uz"])
    return s.format(**kw) if kw else s


def all_labels(key: str) -> set[str]:
    return set(T[key].values())


def lang_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="🇺🇿 O'zbekcha", callback_data="lang:uz")
    b.button(text="🇷🇺 Русский", callback_data="lang:ru")
    b.button(text="🇬🇧 English", callback_data="lang:en")
    b.adjust(1)
    return b.as_markup()


def main_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=tr("m_calc", lang))],
            [KeyboardButton(text=tr("m_demos", lang)), KeyboardButton(text=tr("m_prices", lang))],
            [KeyboardButton(text=tr("m_faq", lang)), KeyboardButton(text=tr("m_human", lang))],
            [KeyboardButton(text=tr("m_lang", lang))],
        ],
        resize_keyboard=True,
    )


def services_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for key, cfg in SERVICES.items():
        b.button(
            text=f"{cfg['icon']} {cfg['name'][lang]} · {cfg['price'][lang]}",
            callback_data=f"srv:{key}",
        )
    b.adjust(1)
    return b.as_markup()


def addons_kb(lang: str, srv: str, picked: list[str]) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    cfg = SERVICES[srv]
    b.button(text=cfg["demo_label"][lang], url=cfg["demo_url"])
    for k, labels in ADDONS.items():
        mark = "✅ " if k in picked else "⬜ "
        b.button(text=f"{mark}{labels[lang]}", callback_data=f"add:{k}")
    b.button(text=tr("continue", lang), callback_data="add_done")
    b.adjust(1)
    return b.as_markup()


def demos_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.button(text="🌐 TapFlow Portfolio", url=PORTFOLIO_URL)
    for cfg in SERVICES.values():
        b.button(text=cfg["demo_label"][lang], url=cfg["demo_url"])
    b.button(text=tr("m_calc", lang), callback_data="start_calc")
    b.adjust(1)
    return b.as_markup()


def prices_text(lang: str) -> str:
    header = {
        "uz": "💰 <b>TapFlow xizmatlari va boshlang'ich narxlar</b>\n<i>(Aniq narx vazifa hajmiga qarab boshlashdan oldin qat'iy kelishiladi)</i>\n",
        "ru": "💰 <b>Услуги и базовые цены TapFlow</b>\n<i>(Точная цена фиксируется до старта работ без скрытых доплат)</i>\n",
        "en": "💰 <b>TapFlow Services & Transparent Pricing</b>\n<i>(Fixed quote agreed upfront before any work starts)</i>\n",
    }[lang]
    lines = [header]
    for cfg in SERVICES.values():
        lines.append(
            f"{cfg['icon']} <b>{cfg['name'][lang]}</b>\n"
            f"   💵 {cfg['price'][lang]} · ⏱ {cfg['time'][lang]}"
        )
    footer = {
        "uz": "\n👇 O'zingizga mos loyihani 30 soniyada hisoblash uchun bosing:",
        "ru": "\n👇 Рассчитайте свой проект за 30 секунд:",
        "en": "\n👇 Tap below to estimate your project in 30 seconds:",
    }[lang]
    lines.append(footer)
    return "\n".join(lines)


router = Router()


@router.message(CommandStart())
async def cmd_start(m: Message, command: CommandObject, state: FSMContext):
    await state.clear()
    raw_src = (command.args or "").strip().lower()
    src = re.sub(r"[^a-z0-9_-]", "", raw_src)[:24] if raw_src else ""
    upsert_user(m.from_user.id, m.from_user.username or "", m.from_user.full_name or "", source=src)
    await m.answer(T["choose_lang"], reply_markup=lang_kb())


@router.message(Command("language"))
@router.message(F.text.in_(all_labels("m_lang")))
async def cmd_lang(m: Message, state: FSMContext):
    await state.clear()
    await m.answer(T["choose_lang"], reply_markup=lang_kb())


@router.message(Command("myid"))
async def cmd_myid(m: Message):
    linked = is_admin(m.from_user.id, m.from_user.username or "")
    admins = ", ".join(str(x) for x in sorted(get_admin_ids())) or "not set"
    await m.answer(
        f"🆔 Your Telegram ID: <code>{m.from_user.id}</code>\n"
        f"👑 Admin linked ({OWNER_HANDLE}): <code>{admins}</code>"
        + ("\n✅ Siz admin sifatida bog'landingiz!" if linked else "")
    )


@router.message(Command("leads"))
async def cmd_leads(m: Message):
    if not is_admin(m.from_user.id, m.from_user.username or ""):
        return
    with db() as con:
        rows = con.execute(
            "SELECT id, created, source, service, price, full_name, username, contact, brief "
            "FROM leads ORDER BY id DESC LIMIT 15"
        ).fetchall()
    if not rows:
        return await m.answer("📭 Hozircha arizalar yo'q (leads.db bo'sh).")
    lines = ["📋 <b>Oxirgi 15 ta ariza (TapFlow):</b>\n"]
    for lid, cr, src, srv, pr, fn, un, ct, br in rows:
        u_str = f"@{un}" if un else html.escape(fn or "User")
        lines.append(
            f"<b>#{lid}</b> [{html.escape(src)}] · {cr}\n"
            f"🔹 {html.escape(srv)} ({html.escape(pr)})\n"
            f"👤 {u_str} · 📞 <code>{html.escape(ct)}</code>\n"
            f"📝 {html.escape((br or '-')[:80])}\n"
        )
    await m.answer("\n".join(lines))


@router.message(Command("stats"))
async def cmd_stats(m: Message):
    if not is_admin(m.from_user.id, m.from_user.username or ""):
        return
    with db() as con:
        u_cnt = con.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        l_cnt = con.execute("SELECT COUNT(*) FROM leads").fetchone()[0]
        by_src = con.execute("SELECT source, COUNT(*) FROM leads GROUP BY source ORDER BY COUNT(*) DESC").fetchall()
        by_srv = con.execute("SELECT service, COUNT(*) FROM leads GROUP BY service ORDER BY COUNT(*) DESC").fetchall()
    src_txt = "\n".join(f"• {s}: <b>{c}</b>" for s, c in by_src) or "• —"
    srv_txt = "\n".join(f"• {s}: <b>{c}</b>" for s, c in by_srv) or "• —"
    await m.answer(
        f"📊 <b>TapFlow Bot Statistikasi</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{u_cnt}</b>\n"
        f"🔥 Jami arizalar (Leads): <b>{l_cnt}</b>\n\n"
        f"📡 <b>Manbalar bo'yicha:</b>\n{src_txt}\n\n"
        f"🛠 <b>Xizmatlar bo'yicha:</b>\n{srv_txt}"
    )


@router.message(Command("setup_profile"))
async def cmd_setup_profile(m: Message, bot: Bot):
    if ADMIN_ID and m.from_user.id != ADMIN_ID:
        return
    profiles = {
        "": (
            "⚡ TapFlow Studio — Telegram Bots, Mini Apps, Websites & Automation in 2–7 days.\n\n"
            f"Tap Start to see 6 live demos & calculate your project price! {PORTFOLIO_URL}",
            f"TapFlow Studio · Bots, Mini Apps & Websites · {PORTFOLIO_URL}",
            [BotCommand(command="start", description="Start & calculate project"), BotCommand(command="language", description="Change language")],
        ),
        "uz": (
            "⚡ TapFlow Studio — Biznes uchun Telegram botlar, Mini App do'konlar, sotuvchi saytlar va avtomatlashtirish (2–7 kunda).\n\n"
            f"Boshlash tugmasini bosib 6 ta jonli demoni ko'ring va narxni 30 soniyada hisoblang! {PORTFOLIO_URL}",
            "TapFlow Studio · Telegram bot, Mini App va Saytlar",
            [BotCommand(command="start", description="Boshlash va narx hisoblash"), BotCommand(command="language", description="Tilni o'zgartirish")],
        ),
        "ru": (
            "⚡ TapFlow Studio — Разработка Telegram-ботов, Mini App магазинов, продающих сайтов и парсеров за 2–7 дней.\n\n"
            f"Нажмите Старт, чтобы посмотреть 6 живых демо и рассчитать стоимость! {PORTFOLIO_URL}",
            "TapFlow Studio · Telegram-боты, Mini App и сайты",
            [BotCommand(command="start", description="Начать и рассчитать проект"), BotCommand(command="language", description="Сменить язык")],
        ),
    }
    for lc, (desc, short, cmds) in profiles.items():
        kw = {"language_code": lc} if lc else {}
        await bot.set_my_description(description=desc, **kw)
        await bot.set_my_short_description(short_description=short, **kw)
        await bot.set_my_commands(commands=cmds, **kw)
    await m.answer("✅ TapFlow bot profili, tavsifi va menyu buyruqlari (UZ/RU/EN) yangilandi!")


@router.callback_query(F.data.startswith("lang:"))
async def pick_lang(c: CallbackQuery):
    lang = c.data.split(":", 1)[1]
    upsert_user(c.from_user.id, c.from_user.username or "", c.from_user.full_name or "", lang=lang)
    await c.message.delete()
    await c.message.answer(tr("welcome", lang), reply_markup=main_kb(lang))
    await c.answer()


@router.message(F.text.in_(all_labels("m_calc")))
async def menu_calc(m: Message, state: FSMContext):
    await state.clear()
    lang = lang_of(m.from_user.id)
    await m.answer(tr("pick_service", lang), reply_markup=services_kb(lang))


@router.callback_query(F.data == "start_calc")
async def cb_start_calc(c: CallbackQuery, state: FSMContext):
    await state.clear()
    lang = lang_of(c.from_user.id)
    await c.message.answer(tr("pick_service", lang), reply_markup=services_kb(lang))
    await c.answer()


@router.callback_query(F.data.startswith("srv:"))
async def cb_pick_service(c: CallbackQuery, state: FSMContext):
    srv = c.data.split(":", 1)[1]
    if srv not in SERVICES:
        return await c.answer()
    lang = lang_of(c.from_user.id)
    cfg = SERVICES[srv]
    await state.set_state(LeadForm.addons)
    await state.update_data(srv=srv, addons=[])
    await c.message.edit_text(
        tr("pick_addons", lang, srv=cfg["name"][lang], price=cfg["price"][lang], time=cfg["time"][lang]),
        reply_markup=addons_kb(lang, srv, []),
    )
    await c.answer()


@router.callback_query(LeadForm.addons, F.data.startswith("add:"))
async def cb_toggle_addon(c: CallbackQuery, state: FSMContext):
    addon = c.data.split(":", 1)[1]
    data = await state.get_data()
    srv = data["srv"]
    picked: list[str] = list(data.get("addons", []))
    if addon in picked:
        picked.remove(addon)
    elif addon in ADDONS:
        picked.append(addon)
    await state.update_data(addons=picked)
    lang = lang_of(c.from_user.id)
    cfg = SERVICES[srv]
    await c.message.edit_text(
        tr("pick_addons", lang, srv=cfg["name"][lang], price=cfg["price"][lang], time=cfg["time"][lang]),
        reply_markup=addons_kb(lang, srv, picked),
    )
    await c.answer()


@router.callback_query(LeadForm.addons, F.data == "add_done")
async def cb_addons_done(c: CallbackQuery, state: FSMContext):
    lang = lang_of(c.from_user.id)
    await state.set_state(LeadForm.brief)
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=tr("skip_btn", lang))],
            [KeyboardButton(text=tr("cancel_btn", lang))],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    await c.message.answer(tr("ask_brief", lang), reply_markup=kb)
    await c.answer()


@router.message(F.text.in_(all_labels("cancel_btn")))
async def cancel_any(m: Message, state: FSMContext):
    await state.clear()
    lang = lang_of(m.from_user.id)
    await m.answer(tr("cancelled", lang), reply_markup=main_kb(lang))


@router.message(LeadForm.brief)
async def step_brief(m: Message, state: FSMContext):
    lang = lang_of(m.from_user.id)
    txt = (m.text or "").strip()
    brief = "—" if txt in all_labels("skip_btn") else txt[:600]
    await state.update_data(brief=brief)
    await state.set_state(LeadForm.contact)
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=tr("share_phone", lang), request_contact=True)],
            [KeyboardButton(text=tr("cancel_btn", lang))],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    await m.answer(tr("ask_contact", lang), reply_markup=kb)


@router.message(LeadForm.contact)
async def step_contact(m: Message, state: FSMContext, bot: Bot):
    uid = m.from_user.id
    lang, source = get_user_meta(uid)
    if m.contact and m.contact.phone_number:
        contact = m.contact.phone_number
    else:
        contact = (m.text or "").strip()[:120]
        if not contact:
            return await m.answer(tr("ask_contact", lang))

    data = await state.get_data()
    srv_key = data.get("srv", "bot")
    cfg = SERVICES[srv_key]
    picked = data.get("addons", [])
    addons_str = ", ".join(ADDONS[a][lang] for a in picked if a in ADDONS) or "—"
    brief = data.get("brief", "—")
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    with db() as con:
        cur = con.execute(
            """INSERT INTO leads(user_id, username, full_name, lang, source, service, price, addons, brief, contact, created)
               VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
            (
                uid,
                m.from_user.username or "",
                m.from_user.full_name or "",
                lang,
                source,
                cfg["name"]["en"],
                cfg["price"][lang],
                addons_str,
                brief,
                contact,
                now,
            ),
        )
        lead_id = cur.lastrowid

    await state.clear()
    await m.answer(
        tr(
            "lead_done",
            lang,
            id=lead_id,
            srv=cfg["name"][lang],
            price=cfg["price"][lang],
            addons=html.escape(addons_str),
            url=PORTFOLIO_URL,
            owner=OWNER_HANDLE,
        ),
        reply_markup=main_kb(lang),
        disable_web_page_preview=True,
    )

    uname = f"@{m.from_user.username}" if m.from_user.username else f"<a href='tg://user?id={uid}'>Profilga o'tish</a>"
    admin_text = (
        f"🔥 <b>YANGI MIJOZ ARIZASI #{lead_id} (TapFlow)</b>\n\n"
        f"📡 Manba: <b>{html.escape(source.upper())}</b> · Til: <b>{lang.upper()}</b>\n"
        f"🛠 Xizmat: <b>{html.escape(cfg['name']['uz'])}</b>\n"
        f"💰 Byudjet mo'ljali: <b>{html.escape(cfg['price'][lang])}</b>\n"
        f"🧩 Qo'shimcha: {html.escape(addons_str)}\n"
        f"📝 Izoh: <i>{html.escape(brief)}</i>\n\n"
        f"👤 Ism: {html.escape(m.from_user.full_name or '')} ({uname})\n"
        f"📞 Kontakt: <code>{html.escape(contact)}</code>\n"
        f"🕒 Vaqt: {now}"
    )
    for aid in get_admin_ids():
        try:
            await bot.send_message(aid, admin_text)
        except Exception as exc:
            logging.warning("Failed to notify admin_id=%s: %s", aid, exc)


@router.message(F.text.in_(all_labels("m_demos")))
async def menu_demos(m: Message):
    lang = lang_of(m.from_user.id)
    await m.answer(tr("demos_text", lang), reply_markup=demos_kb(lang), disable_web_page_preview=True)


@router.message(F.text.in_(all_labels("m_prices")))
async def menu_prices(m: Message):
    lang = lang_of(m.from_user.id)
    b = InlineKeyboardBuilder()
    b.button(text=tr("m_calc", lang), callback_data="start_calc")
    await m.answer(prices_text(lang), reply_markup=b.as_markup())


@router.message(F.text.in_(all_labels("m_faq")))
async def menu_faq(m: Message):
    lang = lang_of(m.from_user.id)
    b = InlineKeyboardBuilder()
    b.button(text=tr("m_calc", lang), callback_data="start_calc")
    await m.answer(tr("faq_text", lang), reply_markup=b.as_markup())


@router.message(F.text.in_(all_labels("m_human")))
async def menu_human(m: Message):
    lang = lang_of(m.from_user.id)
    b = InlineKeyboardBuilder()
    b.button(text=f"✈️ {OWNER_HANDLE}", url=f"https://t.me/{OWNER_HANDLE.lstrip('@')}")
    b.button(text=tr("m_calc", lang), callback_data="start_calc")
    b.adjust(1)
    await m.answer(
        tr("human_text", lang, owner=OWNER_HANDLE, url=PORTFOLIO_URL),
        reply_markup=b.as_markup(),
        disable_web_page_preview=True,
    )


@router.message()
async def smart_consultant_fallback(m: Message):
    """Rule-based zero-API-cost sales responder for free-text customer messages."""
    lang = lang_of(m.from_user.id)
    q = (m.text or "").lower()

    if any(w in q for w in ("narx", "qancha", "pul", "price", "cost", "how much", "цена", "сколько", "стоимость", "прайс")):
        b = InlineKeyboardBuilder()
        b.button(text=tr("m_calc", lang), callback_data="start_calc")
        return await m.answer(prices_text(lang), reply_markup=b.as_markup())

    if any(w in q for w in ("demo", "namuna", "misol", "portfolio", "демо", "пример", "портфолио", "salon", "салон", "shop", "магазин", "do'kon", "dokon")):
        return await m.answer(tr("demos_text", lang), reply_markup=demos_kb(lang), disable_web_page_preview=True)

    if any(w in q for w in ("qimmat", "arzon", "kafolat", "ishonch", "hosting", "server", "дорого", "гарант", "хостинг", "оплат", "to'lov", "tolov")):
        b = InlineKeyboardBuilder()
        b.button(text=tr("m_calc", lang), callback_data="start_calc")
        return await m.answer(tr("faq_text", lang), reply_markup=b.as_markup())

    await m.answer(tr("pick_service", lang), reply_markup=services_kb(lang))


async def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if not TOKEN:
        raise SystemExit("ERROR: Set BOT_TOKEN in .env first (get one from @BotFather).")
    db().close()
    bot = Bot(TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)
    await bot.delete_webhook(drop_pending_updates=True)
    logging.info("TapFlow 24/7 Sales Bot started polling...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
