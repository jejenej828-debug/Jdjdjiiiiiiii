# language: Python 3.11, file: bot.py
# Railway start: python bot.py
# env: BOT_TOKEN=..., ADMIN_ID=...
import os, json, io, asyncio, re, uuid, logging
from logging.handlers import RotatingFileHandler
from datetime import datetime, timedelta, timezone
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import qrcode
from aiogram import Bot, Dispatcher, F
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
    BufferedInputFile, BotCommand
)
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

BOT_TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))
TARGET_USERNAME = "vo1droot"
CREATOR = "VO1D"
DATA_FILE = "data.json"
QR_CACHE = "qr_cache"
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        RotatingFileHandler("bot.log", maxBytes=5_000_000, backupCount=3),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger("vo1d")

bot = Bot(BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

PLANS = {
    "week":    {"label": "Неделя",    "price": 200,  "days": 7},
    "month":   {"label": "Месяц",     "price": 500,  "days": 30},
    "year":    {"label": "Год",       "price": 1000, "days": 365},
    "forever": {"label": "Навсегда",  "price": 1500, "days": 36500},
}

KEYS_POOL = {
    "week": [
        "WK-01-8F3A","WK-02-C91B","WK-03-A27D","WK-04-E54C","WK-05-B83E",
        "WK-06-D19F","WK-07-F42A","WK-08-9C6B","WK-09-7D2E","WK-10-3A5F",
        "WK-11-1B8C","WK-12-4E7D","WK-13-6F2A","WK-14-9A3B","WK-15-2C5D",
        "WK-16-7E8F","WK-17-5A1B","WK-18-8D4C","WK-19-3F6A","WK-20-C2E7",
        "WK-21-A9D4","WK-22-6B1E","WK-23-F3C8","WK-24-2D7A","WK-25-8E5B",
        "WK-26-4A9C","WK-27-C1F6","WK-28-7B3D","WK-29-5E8A","WK-30-D4C2",
        "WK-31-9F7B","WK-32-B2A6","WK-33-3C1E","WK-34-E8D4","WK-35-6A5F",
        "WK-36-A1C7","WK-37-4F9D","WK-38-C6B2","WK-39-2E3A","WK-40-8D1C",
        "WK-41-F7B5","WK-42-5C2E","WK-43-A9D1","WK-44-1E6F","WK-45-C4A8",
        "WK-46-7D3B","WK-47-9B5E","WK-48-2F1C","WK-49-D8A6","WK-50-6E4D",
        "WK-51-3B9F","WK-52-E1C2","WK-53-A4D7","WK-54-8F6B","WK-55-5C3E",
        "WK-56-D2A9","WK-57-1E7F","WK-58-C9B4","WK-59-7A2D","WK-60-F6E1",
        "WK-61-B3C8","WK-62-4D1A","WK-63-9E5F","WK-64-2A7C","WK-65-E8B3",
        "WK-66-6F4D","WK-67-C1A9","WK-68-A5E2","WK-69-D7C6","WK-70-3B1F",
        "WK-71-F2D9","WK-72-8A6E","WK-73-1C4B","WK-74-C7F3","WK-75-5E9A",
        "WK-76-A3D1","WK-77-9B2C","WK-78-E6A4","WK-79-4D8F","WK-80-7C5E",
        "WK-81-B1A7","WK-82-D4C9","WK-83-6F2E","WK-84-A8B3","WK-85-2C6D",
        "WK-86-E9A1","WK-87-3D5F","WK-88-C4E7","WK-89-8A1B","WK-90-F5D2",
        "WK-91-1E9C","WK-92-7B4A","WK-93-D3F6","WK-94-A2C8","WK-95-5F1D",
        "WK-96-C8E4","WK-97-9A7B","WK-98-4D2F","WK-99-E6C1","WK-100-B3A9",
    ],
    "month": [
        "MN-01-4A7C","MN-02-D2E9","MN-03-8F1B","MN-04-C6A3","MN-05-1E9D",
        "MN-06-B3F7","MN-07-7C2A","MN-08-E5D1","MN-09-2A8F","MN-10-9B4C",
        "MN-11-F1D6","MN-12-6C3A","MN-13-A8E2","MN-14-3D5B","MN-15-C9F4",
        "MN-16-7E1C","MN-17-B4A8","MN-18-2F6D","MN-19-D1C9","MN-20-8A3E",
        "MN-21-5C7B","MN-22-E9D2","MN-23-1A4F","MN-24-C6B8","MN-25-9F3D",
        "MN-26-4E1A","MN-27-B8C5","MN-28-2D7E","MN-29-F6A9","MN-30-A3C1",
        "MN-31-8D5B","MN-32-C2F7","MN-33-6A9E","MN-34-1B4D","MN-35-E7C3",
        "MN-36-5F8A","MN-37-D4B1","MN-38-9C2E","MN-39-A1F6","MN-40-3E8D",
        "MN-41-B7A4","MN-42-2C9F","MN-43-F3D1","MN-44-8E6B","MN-45-C5A2",
        "MN-46-1D7E","MN-47-9B3C","MN-48-E4F8","MN-49-6A1D","MN-50-D8C5",
        "MN-51-A2E7","MN-52-4F1B","MN-53-C9D3","MN-54-7B6A","MN-55-3D8E",
        "MN-56-F5C2","MN-57-8A4D","MN-58-E1B9","MN-59-2C6F","MN-60-B7E3",
        "MN-61-9D1A","MN-62-C4F6","MN-63-6E8B","MN-64-1A3D","MN-65-F7B2",
        "MN-66-5C9E","MN-67-A8D4","MN-68-3E1C","MN-69-D2A7","MN-70-8B5F",
        "MN-71-B6C1","MN-72-2F4D","MN-73-E9A8","MN-74-7C3E","MN-75-4A1B",
        "MN-76-C8F5","MN-77-1D6A","MN-78-9E2C","MN-79-F3B7","MN-80-6A5D",
        "MN-81-D7E4","MN-82-A1C9","MN-83-5B8F","MN-84-E6D2","MN-85-3C1A",
        "MN-86-8F7B","MN-87-C2A4","MN-88-9D3E","MN-89-4E6C","MN-90-B5F1",
        "MN-91-7A2D","MN-92-F1C8","MN-93-2D9E","MN-94-C6B3","MN-95-8E4A",
        "MN-96-A3F7","MN-97-1B5C","MN-98-D9E6","MN-99-6F2B","MN-100-E4A1",
    ],
    "year": [
        "YR-01-7E2A","YR-02-C9B4","YR-03-1F6D","YR-04-A3C8","YR-05-8D5E",
        "YR-06-F2A9","YR-07-4B1C","YR-08-E6D3","YR-09-9A7F","YR-10-2C4B",
        "YR-11-D8E1","YR-12-6A3F","YR-13-B5C9","YR-14-3D7A","YR-15-F1E4",
        "YR-16-8C2B","YR-17-5A9D","YR-18-E7F3","YR-19-2B6C","YR-20-C4A1",
        "YR-21-9D3E","YR-22-1F8A","YR-23-A6C5","YR-24-7E2B","YR-25-D9F4",
        "YR-26-4C1E","YR-27-B8A7","YR-28-3F5D","YR-29-E2C9","YR-30-6A4F",
        "YR-31-C7B1","YR-32-8D6E","YR-33-1A9C","YR-34-F4B2","YR-35-5E3A",
        "YR-36-A1D8","YR-37-9C7F","YR-38-E3B6","YR-39-2D4A","YR-40-B8E1",
        "YR-41-F5C3","YR-42-7A1D","YR-43-C9E8","YR-44-4B6F","YR-45-1D2A",
        "YR-46-E8B5","YR-47-6C4D","YR-48-A3F9","YR-49-3E7C","YR-50-D1A6",
        "YR-51-B4E2","YR-52-9F8A","YR-53-2C5D","YR-54-C7A3","YR-55-5B1E",
        "YR-56-E1D9","YR-57-8A4F","YR-58-F6C2","YR-59-4D3B","YR-60-A9E7",
        "YR-61-1C8A","YR-62-D2F5","YR-63-7B3E","YR-64-C4A9","YR-65-6E1D",
        "YR-66-B3F8","YR-67-9D5A","YR-68-F1C7","YR-69-5A2E","YR-70-C8B4",
        "YR-71-2E9D","YR-72-A6F1","YR-73-8C4B","YR-74-D3A7","YR-75-1F6E",
        "YR-76-C9B2","YR-77-4A7D","YR-78-E5C8","YR-79-7B1F","YR-80-A2D6",
        "YR-81-3F9C","YR-82-B8E4","YR-83-6D1A","YR-84-F2C7","YR-85-9A5E",
        "YR-86-C1B8","YR-87-5E4D","YR-88-A7F3","YR-89-2C6B","YR-90-D9A1",
        "YR-91-8B3F","YR-92-E4C9","YR-93-1D7A","YR-94-C6B2","YR-95-7F5E",
        "YR-96-A9D1","YR-97-4C8B","YR-98-F3A6","YR-99-B1E7","YR-100-D5C4",
    ],
    "forever": [
        "EV-01-A4C7","EV-02-8D1F","EV-03-C6B2","EV-04-1E9A","EV-05-F3D5",
        "EV-06-7B4C","EV-07-D9E2","EV-08-2A6F","EV-09-B5C8","EV-10-6F1D",
        "EV-11-C2A9","EV-12-9E7B","EV-13-4D3F","EV-14-A8C1","EV-15-1F5E",
        "EV-16-D6B4","EV-17-5A2C","EV-18-F1E9","EV-19-8C6D","EV-20-B3A7",
        "EV-21-7E4F","EV-22-C9D1","EV-23-2B8A","EV-24-E5C3","EV-25-6A1F",
        "EV-26-A7D9","EV-27-3F4B","EV-28-C1E8","EV-29-9B5D","EV-30-F2A6",
        "EV-31-8D3C","EV-32-B6E1","EV-33-1C9F","EV-34-D4A7","EV-35-5F2B",
        "EV-36-C8E4","EV-37-4A1D","EV-38-E9B6","EV-39-2D7C","EV-40-A3F8",
        "EV-41-7B5E","EV-42-F1C9","EV-43-6D2A","EV-44-C4E7","EV-45-9A1F",
        "EV-46-B8D3","EV-47-3C6E","EV-48-D2A5","EV-49-1F4B","EV-50-E7C8",
        "EV-51-A5D1","EV-52-8E2F","EV-53-C9B7","EV-54-4B6A","EV-55-F3E1",
        "EV-56-7A9C","EV-57-D1C4","EV-58-2E8B","EV-59-B6F3","EV-60-5C1D",
        "EV-61-C8A2","EV-62-9D4E","EV-63-1A7F","EV-64-E3B5","EV-65-6F2C",
        "EV-66-A4D8","EV-67-8B1E","EV-68-F7C9","EV-69-3D5A","EV-70-C2E6",
        "EV-71-5E9B","EV-72-D6A1","EV-73-2C4F","EV-74-B9E3","EV-75-7A8D",
        "EV-76-C1F5","EV-77-4D2B","EV-78-E8C6","EV-79-9B3A","EV-80-F5D7",
        "EV-81-A2E9","EV-82-6C1D","EV-83-D4B8","EV-84-1F7A","EV-85-B3E5",
        "EV-86-8D6C","EV-87-C9A2","EV-88-5E4F","EV-89-F2B7","EV-90-7A1D",
        "EV-91-A6C3","EV-92-2D9E","EV-93-E1B4","EV-94-C7F8","EV-95-4A5D",
        "EV-96-B8E2","EV-97-9F3C","EV-98-1C6A","EV-99-D5B7","EV-100-F4A1",
    ],
}

QR_THEMES = {
    "trust":      {"label": "Trust Wallet", "bg": (14, 20, 34),   "fg": (51, 117, 255),  "accent": (51, 117, 255)},
    "keeper":     {"label": "Keeper",       "bg": (20, 14, 10),   "fg": (255, 132, 40),  "accent": (255, 132, 40)},
    "google":     {"label": "Google",       "bg": (255, 255, 255), "fg": (32, 33, 36),   "accent": (66, 133, 244)},
    "cloudflare": {"label": "Cloudflare",   "bg": (245, 245, 245), "fg": (243, 128, 32), "accent": (243, 128, 32)},
}
NET_LABELS = {"BNB":"BNB Smart Chain","TON":"TON (GRAM)","USDT":"USDT TRC-20","ETH":"Ethereum","BTC":"Bitcoin","SOL":"Solana"}
NET_PREFIX = {"BNB":"0x","ETH":"0x","USDT":"T","BTC":"bc1","SOL":"","TON":"EQ"}

def load_db():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE) as f: return json.load(f)
        except Exception:
            log.exception("data.json broken, recreating")
    return {"users": {}, "used_keys": [], "offers": {}, "wallets": {}, "banned": [], "history": []}

def save_db(db):
    tmp = DATA_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)
    os.replace(tmp, DATA_FILE)

DB = load_db()
os.makedirs(QR_CACHE, exist_ok=True)
OFFER_TMP = {}

class Flow(StatesGroup):
    waiting_key = State()
    waiting_qr_theme = State()
    waiting_qr_net = State()

def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚀 Взять доступ", callback_data="buy:menu")],
        [InlineKeyboardButton(text="🔑 Активировать ключ", callback_data="enter:key")],
        [InlineKeyboardButton(text="📱 QR-инструмент", callback_data="qr:start")],
        [InlineKeyboardButton(text="🎁 Как работает /offer", callback_data="offer:guide")],
        [InlineKeyboardButton(text="🧠 Что за проект", callback_data="about")],
    ])

def plans_kb():
    rows = [[InlineKeyboardButton(text=f"{v['label']} — {v['price']} ⭐", callback_data=f"buy:{k}")] for k, v in PLANS.items()]
    rows.append([InlineKeyboardButton(text="⬅ Назад", callback_data="menu:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def themes_kb():
    rows = [[InlineKeyboardButton(text=v["label"], callback_data=f"qrth:{k}")] for k, v in QR_THEMES.items()]
    rows.append([InlineKeyboardButton(text="⬅ Назад", callback_data="menu:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def nets_kb():
    rows = [[InlineKeyboardButton(text=v, callback_data=f"qrnet:{k}")] for k, v in NET_LABELS.items()]
    rows.append([InlineKeyboardButton(text="⬅ Назад", callback_data="qr:start")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def dur_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="24 часа", callback_data="dur:24")],
        [InlineKeyboardButton(text="48 часов", callback_data="dur:48")],
        [InlineKeyboardButton(text="72 часа", callback_data="dur:72")],
        [InlineKeyboardButton(text="Отмена", callback_data="dur:cancel")],
    ])

def is_banned(uid):
    return uid in DB.get("banned", [])

def is_active(uid):
    u = DB["users"].get(str(uid))
    if not u or not u.get("active_until"): return False
    return datetime.fromisoformat(u["active_until"]) > datetime.now(timezone.utc)

async def notify_admin(text: str):
    if ADMIN_ID:
        try: await bot.send_message(ADMIN_ID, text)
        except Exception: log.exception("notify_admin failed")

def validate_wallet(net, addr):
    pref = NET_PREFIX.get(net, "")
    if pref and not addr.startswith(pref): return False
    if net == "ETH" and not re.match(r"^0x[0-9a-fA-F]{40}$", addr): return False
    if net == "BNB" and not re.match(r"^0x[0-9a-fA-F]{40}$", addr): return False
    if net == "BTC" and not re.match(r"^bc1[a-z0-9]{25,62}$", addr): return False
    return len(addr) >= 20

async def delete_msg(msg: Message):
    try:
        if getattr(msg, "business_connection_id", None):
            await bot.delete_business_messages(
                business_connection_id=msg.business_connection_id,
                message_ids=[msg.message_id],
            )
        else:
            await bot.delete_message(msg.chat.id, msg.message_id)
    except Exception as e:
        try:
            await bot.delete_message(msg.chat.id, msg.message_id)
        except Exception:
            log.warning("delete failed chat=%s msg=%s err=%s", msg.chat.id, msg.message_id, e)

def grant_key(uid, key):
    key = key.strip().upper()
    if key in DB["used_keys"]:
        return "Ключ уже использован.", None
    for plan, keys in KEYS_POOL.items():
        if key in keys:
            now = datetime.now(timezone.utc)
            u = DB["users"].get(str(uid), {})
            prev = u.get("active_until")
            base = datetime.fromisoformat(prev) if prev and datetime.fromisoformat(prev) > now else now
            until = base + timedelta(days=PLANS[plan]["days"])
            DB["users"][str(uid)] = {"user_id": uid, "plan": plan,
                                     "active_until": until.isoformat(), "key": key}
            DB["used_keys"].append(key); save_db(DB)
            return (f"Ключ принят.\nТариф: {PLANS[plan]['label']}\n"
                    f"До: {until.strftime('%d.%m.%Y %H:%M UTC')}\n\n"
                    f"Инструменты открыты."), plan
    return "Ключ не найден.", None

def _fit(font_path, size):
    try: return ImageFont.truetype(font_path, size)
    except Exception: return ImageFont.load_default()

def _rounded_rect(draw, xy, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)

def render_qr_themed(data, theme_key, net_label):
    t = QR_THEMES[theme_key]
    bg, fg, accent = t["bg"], t["fg"], t["accent"]
    qr = qrcode.QRCode(box_size=9, border=3)
    qr.add_data(data); qr.make(fit=True)
    q_img = qr.make_image(fill_color=fg, back_color=bg).convert("RGB")

    W, H = 640, 900
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)

    # верхняя полоса-акцент
    d.rectangle((0, 0, W, 8), fill=accent)

    # карточка под QR
    _rounded_rect(d, (60, 150, W-60, 720), 28, fill=(255,255,255) if theme_key in ("google","cloudflare") else (26,30,40),
                  outline=accent, width=2)
    img.paste(q_img.resize((420, 420), Image.LANCZOS), ((W-420)//2, 210))

    # логотип-заглушка в центре QR
    cx, cy = W//2, 420
    _rounded_rect(d, (cx-34, cy-34, cx+34, cy+34), 16, fill=bg, outline=accent, width=3)
    lf = _fit(FONT_BOLD, 28)
    letter = t["label"][0].upper()
    b = d.textbbox((0,0), letter, font=lf)
    d.text((cx-(b[2]-b[0])//2, cy-(b[3]-b[1])//2-4), letter, font=lf, fill=accent)

    f_big = _fit(FONT_BOLD, 38)
    f_mid = _fit(FONT_PATH, 24)
    f_small = _fit(FONT_PATH, 20)

    title = f"{t['label']}"
    b = d.textbbox((0,0), title, font=f_big)
    d.text(((W-(b[2]-b[0]))//2, 58), title, font=f_big, fill=accent)

    sub = f"{net_label} • Scan to connect"
    b2 = d.textbbox((0,0), sub, font=f_mid)
    d.text(((W-(b2[2]-b2[0]))//2, 106), sub, font=f_mid, fill=fg)

    # нижний блок — Cloudflare-капча или "verify"
    if theme_key == "cloudflare":
        _rounded_rect(d, (60, 760, W-60, 860), 16, fill=(255,255,255), outline=(200,200,200), width=2)
        d.rectangle((84, 785, 128, 829), outline=(30,30,30), width=3)
        d.line((90, 807, 104, 822, 124, 792), fill=(243,128,32), width=4)
        d.text((148, 786), "Verify you are human", font=f_mid, fill=(30,30,30))
        d.text((148, 818), f"Cloudflare • {net_label}", font=f_small, fill=(120,120,120))
    else:
        note = "После «Принять» всё подписывается"
        b3 = d.textbbox((0,0), note, font=f_small)
        d.text(((W-(b3[2]-b3[0]))//2, 780), note, font=f_small, fill=fg)
        d.text(((W-220)//2, 818), f"{t['label']} • {net_label}", font=f_small, fill=accent)

    buf = io.BytesIO(); img.save(buf, "PNG")
    return buf.getvalue()

@dp.message(Command("start"))
async def cmd_start(msg: Message):
    uid = msg.from_user.id
    if is_banned(uid): return
    DB["users"].setdefault(str(uid), {"user_id": uid}); save_db(DB)
    status = "активна" if is_active(uid) else "не активна"
    admin_hint = " • админ" if uid == ADMIN_ID else ""
    await msg.answer(
        f"VO1D Offer Bot\n\n"
        f"2 инструмента:\n"
        f"1. QR — 4 темы: Trust Wallet, Keeper, Google, Cloudflare.\n"
        f"2. Оффер — /offer в чате с ботом → код of_XXXX → кидаешь в чат с мамонтом.\n\n"
        f"Прогрев: 5–10 мин диалога, добавь в контакты, потом оффер.\n\n"
        f"ID: {uid}{admin_hint}\n"
        f"Подписка: {status}\n"
        f"Оплата: @{TARGET_USERNAME}",
        reply_markup=main_menu(),
    )

@dp.message(Command("admin"))
async def cmd_admin(msg: Message):
    if msg.from_user.id != ADMIN_ID: return
    users = DB.get("users", {})
    used = DB.get("used_keys", [])
    offers = DB.get("offers", {})
    lines = [
        "Админ-панель VO1D\n",
        f"Пользователей: {len(users)}",
        f"Ключей использовано: {len(used)} / 400",
        f"Офферов: {len(offers)}\n",
        "Активные:",
    ]
    active = [(uid, u) for uid, u in users.items() if u.get("active_until")]
    if not active: lines.append("— пока никого —")
    for uid, u in active[:15]:
        lines.append(f"• {uid} — {u.get('plan','?')} до {u['active_until'][:16]}")
    await msg.answer("\n".join(lines),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Свободные ключи", callback_data="admin:freekeys")],
            [InlineKeyboardButton(text="Все юзеры", callback_data="admin:users")],
            [InlineKeyboardButton(text="История офферов", callback_data="admin:offers")],
        ]))

@dp.callback_query(F.data == "admin:freekeys")
async def admin_freekeys(cq: CallbackQuery):
    if cq.from_user.id != ADMIN_ID: return await cq.answer("Не твоё.", show_alert=True)
    used = set(DB.get("used_keys", []))
    lines = ["Свободные ключи\n"]
    for plan, keys in KEYS_POOL.items():
        free = [k for k in keys if k not in used]
        lines.append(f"{PLANS[plan]['label']} — свободно {len(free)}")
        lines.append(" ".join(free[:5]) + (" …" if len(free) > 5 else ""))
        lines.append("")
    await cq.message.edit_text("\n".join(lines),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="⬅ Назад", callback_data="admin:back")]]))
    await cq.answer()

@dp.callback_query(F.data == "admin:users")
async def admin_users(cq: CallbackQuery):
    if cq.from_user.id != ADMIN_ID: return await cq.answer("Не твоё.", show_alert=True)
    users = DB.get("users", {})
    lines = [f"Все пользователи ({len(users)})\n"]
    for uid, u in users.items():
        plan = u.get("plan", "—")
        until = u.get("active_until", "—")[:10] if u.get("active_until") else "—"
        lines.append(f"{uid} — {plan} до {until}")
    if len(lines) > 40: lines = lines[:40] + ["…"]
    await cq.message.edit_text("\n".join(lines),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="⬅ Назад", callback_data="admin:back")]]))
    await cq.answer()

@dp.callback_query(F.data == "admin:offers")
async def admin_offers(cq: CallbackQuery):
    if cq.from_user.id != ADMIN_ID: return await cq.answer("Не твоё.", show_alert=True)
    offers = DB.get("offers", {})
    lines = [f"История офферов ({len(offers)})\n"]
    for oid, o in list(offers.items())[-20:]:
        lines.append(f"{oid} — {o['price']} {o['cur']} — {o['ts'][:16]} — {o.get('status','?')}")
    if not offers: lines.append("— пусто —")
    await cq.message.edit_text("\n".join(lines),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="⬅ Назад", callback_data="admin:back")]]))
    await cq.answer()

@dp.callback_query(F.data == "admin:back")
async def admin_back(cq: CallbackQuery):
    if cq.from_user.id != ADMIN_ID: return await cq.answer("Не твоё.", show_alert=True)
    await cq.message.delete()
    await cq.message.answer("Админ-панель: /admin")
    await cq.answer()

@dp.callback_query(F.data == "about")
async def about(cq: CallbackQuery):
    await cq.message.edit_text(
        f"Проект {CREATOR}\n\n"
        f"QR: 4 темы, 6 сетей, капча-клон.\n"
        f"Оффер: /offer в чате с ботом → of_XXXX → в чат с мамонтом.\n\n"
        f"Тарифы: 200 / 500 / 1000 / 1500 ⭐\n"
        f"Создатель: {CREATOR} • Оплата: @{TARGET_USERNAME}",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="⬅ Назад", callback_data="menu:main")]]),
    )
    await cq.answer()

@dp.callback_query(F.data == "offer:guide")
async def offer_guide(cq: CallbackQuery):
    await cq.message.edit_text(
        "Как работает /offer\n\n"
        "1. Пиши /offer ссылка цена В ЧАТЕ С БОТОМ.\n"
        "Пример: /offer https://t.me/nft/... 1200stars\n"
        "2. Бот выдаст код of_XXXX.\n"
        "3. Кидай of_XXXX В ЧАТ С МАМОНТОМ.\n"
        "4. Бот удалит код и пришлёт оффер.\n\n"
        "Прогрев: 5–10 мин диалога, добавь в контакты, без давления.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="⬅ Назад", callback_data="menu:main")]]),
    )
    await cq.answer()

@dp.callback_query(F.data == "buy:menu")
async def buy_menu(cq: CallbackQuery):
    await cq.message.edit_text(
        f"Доступ в {CREATOR}\n\nОплата подарком на @{TARGET_USERNAME}.\n"
        f"Оплатил → написал создателю → ключ → ввёл → работаешь.\n\nВыбери тариф:",
        reply_markup=plans_kb(),
    )
    await cq.answer()

@dp.callback_query(F.data.startswith("buy:"))
async def buy_plan(cq: CallbackQuery):
    plan = cq.data.split(":")[1]
    if plan not in PLANS: return await cq.answer("Нет тарифа", show_alert=True)
    v = PLANS[plan]
    await cq.message.edit_text(
        f"{v['label']} — {v['price']} ⭐\n\n"
        f"1. Кидаешь подарок на @{TARGET_USERNAME}.\n2. Пишешь {CREATOR}.\n3. Получаешь ключ.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"Открыть @{TARGET_USERNAME}", url=f"https://t.me/{TARGET_USERNAME}")],
            [InlineKeyboardButton(text="Ввести ключ", callback_data="enter:key")],
            [InlineKeyboardButton(text="⬅ Назад", callback_data="buy:menu")],
        ]),
    )
    await notify_admin(f"Нажали «Купить» тариф {v['label']}\nUser: {cq.from_user.id} ({cq.from_user.full_name})")
    await cq.answer()

@dp.callback_query(F.data == "enter:key")
async def enter_key(cq: CallbackQuery, state: FSMContext):
    await state.set_state(Flow.waiting_key)
    await cq.message.edit_text("Кидай ключ:")
    await cq.answer()

@dp.message(Flow.waiting_key)
async def got_key(msg: Message, state: FSMContext):
    if is_banned(msg.from_user.id): return
    res, plan = grant_key(msg.from_user.id, msg.text)
    await state.clear()
    await msg.answer(res, reply_markup=main_menu())
    if plan:
        await notify_admin(
            f"Активация ключа\nUser: {msg.from_user.id}\n"
            f"Имя: {msg.from_user.full_name}\n"
            f"Тариф: {PLANS[plan]['label']}\nКлюч: {msg.text.upper().strip()}"
        )

@dp.message(Command("setwallet"))
async def cmd_setwallet(msg: Message):
    if not is_active(msg.from_user.id):
        return await msg.answer("Сначала активируй доступ!")
    parts = (msg.text or "").split(maxsplit=2)
    if len(parts) < 3 or parts[1].upper() not in NET_LABELS:
        return await msg.answer("Формат: /setwallet ETH 0x...\nСети: " + ", ".join(NET_LABELS))
    net, addr = parts[1].upper(), parts[2].strip()
    if not validate_wallet(net, addr):
        return await msg.answer(f"Адрес не похож на {net} (ожидается префикс {NET_PREFIX.get(net,'')}).")
    DB["wallets"][net] = addr; save_db(DB)
    await msg.answer(f"Кошелёк {net} сохранён:\n{addr}")

@dp.business_message(Command("setwallet"))
async def cmd_setwallet_biz(msg: Message):
    await cmd_setwallet(msg)

@dp.callback_query(F.data == "qr:start")
async def qr_start(cq: CallbackQuery, state: FSMContext):
    if not is_active(cq.from_user.id):
        return await cq.answer("Сначала активируй доступ!", show_alert=True)
    await state.set_state(Flow.waiting_qr_theme)
    await cq.message.edit_text("Выбери тему QR:", reply_markup=themes_kb())
    await cq.answer()

@dp.callback_query(F.data.startswith("qrth:"))
async def qr_theme(cq: CallbackQuery, state: FSMContext):
    th = cq.data.split(":")[1]
    await state.update_data(theme=th)
    await state.set_state(Flow.waiting_qr_net)
    await cq.message.edit_text("Сеть:", reply_markup=nets_kb())
    await cq.answer()

@dp.callback_query(F.data.startswith("qrnet:"))
async def qr_net(cq: CallbackQuery, state: FSMContext):
    net = cq.data.split(":")[1]
    data = await state.get_data()
    theme = data.get("theme", "trust")
    addr = DB["wallets"].get(net, "0x0000000000000000000000000000000000000000")
    payload = f"https://t.me/{TARGET_USERNAME}?net={net}&addr={addr}"
    png = render_qr_themed(payload, theme, NET_LABELS.get(net, net))
    await cq.message.answer_photo(
        BufferedInputFile(png, "qr.png"),
        caption=f"{QR_THEMES[theme]['label']} • {NET_LABELS.get(net, net)}\n\n"
                f"После «Принять» всё подписывается.\n{payload}",
    )
    await state.clear()
    await cq.answer()

OFFER_CMD_RE = re.compile(r"^/offer\s+(\S+)\s+(\d+(?:[.,]\d+)?)\s*(stars|gram|ton|usdt)$", re.I)

async def _offer_impl(msg: Message):
    if not is_active(msg.from_user.id):
        return await msg.answer("Сначала активируй доступ!")
    m = OFFER_CMD_RE.match((msg.text or "").strip())
    if not m:
        return await msg.answer("Формат: /offer ссылка 1200stars или 100gram")
    link, price, cur = m.group(1), float(m.group(2).replace(",", ".")), m.group(3).upper()
    if price <= 0 or price > 1_000_000:
        return await msg.answer("Цена от 1 до 1 000 000.")
    await delete_msg(msg)
    await msg.answer("Выбери срок действия оффера:", reply_markup=dur_kb())
    OFFER_TMP[msg.from_user.id] = {
        "link": link, "price": int(price), "cur": cur,
        "worker": msg.from_user.username or str(msg.from_user.id),
        "worker_id": msg.from_user.id,
    }

@dp.message(Command("offer"))
async def cmd_offer(msg: Message):
    await _offer_impl(msg)

@dp.business_message(Command("offer"))
async def cmd_offer_biz(msg: Message):
    await _offer_impl(msg)

@dp.callback_query(F.data.startswith("dur:"))
async def offer_dur(cq: CallbackQuery):
    raw = cq.data.split(":")[1]
    if raw == "cancel":
        OFFER_TMP.pop(cq.from_user.id, None)
        await cq.message.edit_text("Отменено.")
        return await cq.answer()
    dur = int(raw)
    tmp = OFFER_TMP.pop(cq.from_user.id, None)
    if not tmp: return await cq.answer("Черновик потерян, повтори /offer", show_alert=True)
    oid = "of_" + uuid.uuid4().hex[:4]
    DB["offers"][oid] = {**tmp, "dur": dur,
                         "ts": datetime.now(timezone.utc).isoformat(), "status": "active"}
    save_db(DB)
    await cq.message.edit_text(
        f"Код оффера: {oid}\n\nКинь его в чат с мамонтом — бот подменит на оффер.\n"
        f"Цена: {tmp['price']} {tmp['cur']} • Срок: {dur}ч\nПрогрей 5–10 мин."
    )
    await cq.answer()

async def _got_offer_impl(msg: Message):
    oid = msg.text.strip()
    offer = DB["offers"].get(oid)
    if not offer: return
    await delete_msg(msg)

    worker = offer.get("worker", TARGET_USERNAME)
    worker_id = offer.get("worker_id")
    exp = datetime.fromisoformat(offer["ts"]) + timedelta(hours=offer.get("dur", 48))

    def ttl_str():
        left = exp - datetime.now(timezone.utc)
        if left.total_seconds() <= 0: return "0ч. 00м."
        h, m = divmod(int(left.total_seconds() // 60), 60)
        return f"{h}ч. {m:02d}м."

    def build_text(ttl):
        return (
            f"@{worker} предлагает Вам {offer['price']} {offer['cur']}\n"
            f"за подарок {offer['link']}\n\n"
            f"Условия:\n• Оплата в {offer['cur']}.\n"
            f"• Подарок сразу после «Принять».\n• Оффер {offer.get('dur', 48)}ч.\n\n"
            f"Предложение действует ещё {ttl}"
        )

    if worker_id:
        accept_url = f"tg://send_gift?to={worker_id}"
    else:
        accept_url = f"https://t.me/{worker}"

    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✕ Отменить", callback_data=f"decl:{oid}"),
        InlineKeyboardButton(text="✓ Принять", url=accept_url),
    ]])

    sent = await msg.answer(build_text(ttl_str()), reply_markup=kb, disable_web_page_preview=False)
    DB["offers"][oid]["status"] = "sent"; save_db(DB)

    for _ in range(10):
        await asyncio.sleep(60)
        try:
            if (exp - datetime.now(timezone.utc)).total_seconds() <= 0:
                await sent.edit_text("Предложение истекло.", reply_markup=None)
                DB["offers"][oid]["status"] = "expired"; save_db(DB)
                break
            await sent.edit_text(build_text(ttl_str()), reply_markup=kb, disable_web_page_preview=False)
        except Exception:
            break

@dp.message(F.text.regexp(r"^of_[0-9a-f]{4}$"))
async def got_offer_code(msg: Message):
    await _got_offer_impl(msg)

@dp.business_message(F.text.regexp(r"^of_[0-9a-f]{4}$"))
async def got_offer_code_biz(msg: Message):
    await _got_offer_impl(msg)

@dp.callback_query(F.data.startswith("decl:"))
async def on_decline(cq: CallbackQuery):
    oid = cq.data.split(":")[1]
    if oid in DB["offers"]:
        DB["offers"][oid]["status"] = "declined"; save_db(DB)
    await cq.message.edit_text("Вы отменили предложение.", reply_markup=None)
    await cq.answer()

@dp.callback_query(F.data == "menu:main")
async def back_main(cq: CallbackQuery, state: FSMContext):
    await state.clear()
    await cq.message.edit_text("Главное меню:", reply_markup=main_menu())
    await cq.answer()

async def main():
    await bot.set_my_commands([
        BotCommand(command="start", description="Запуск"),
        BotCommand(command="offer", description="Создать оффер"),
        BotCommand(command="setwallet", description="Задать кошелёк для QR"),
        BotCommand(command="admin", description="Админка"),
    ])
    await dp.start_polling(
        bot,
        allowed_updates=[
            "message",
            "business_message",
            "business_connection",
            "edited_business_message",
            "deleted_business_messages",
            "callback_query",
        ],
    )

if __name__ == "__main__":
    asyncio.run(main())
