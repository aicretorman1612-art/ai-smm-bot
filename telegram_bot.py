import requests
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# 🔐 TOKENNI BU YERGA QO'YING
TOKEN = "8270385433:AAEl2uSPOBOvIqd0-wf0_Xcwal-wBWg39Q0"

API_URL = "http://127.0.0.1:8000"

# Foydalanuvchi sessioni (tanlangan project saqlanadi)
user_sessions = {}

# ================= START =================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 AI SMM Bot ishga tushdi!\n\n"
        "Komandalar:\n"
        "/projects - Projectlar ro'yxati\n"
        "/select <id> - Project tanlash\n"
        "/generate <topic> <post_type>\n\n"
        "Misol:\n"
        "/generate Yangi yoz sotuv"
    )

# ================= PROJECTS =================

async def projects(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        response = requests.get(f"{API_URL}/projects")

        if response.status_code != 200:
            await update.message.reply_text("⚠️ Backend javob bermadi.")
            return

        data = response.json()

        if not data:
            await update.message.reply_text("Projectlar topilmadi.")
            return

        text = "📂 Projectlar:\n\n"
        for p in data:
            text += f"{p['id']}️⃣ {p['name']}\n"

        await update.message.reply_text(text)

    except:
        await update.message.reply_text("⚠️ Backend bilan aloqa yo‘q.")

# ================= SELECT =================

async def select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) != 1:
        await update.message.reply_text("Format: /select 1")
        return

    try:
        project_id = int(context.args[0])
        user_id = update.effective_user.id

        user_sessions[user_id] = project_id

        await update.message.reply_text(
            f"✅ Project tanlandi: {project_id}\n"
            "Endi /generate yozishingiz mumkin."
        )

    except:
        await update.message.reply_text("ID raqam bo‘lishi kerak.")

# ================= GENERATE =================

async def generate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in user_sessions:
        await update.message.reply_text("Avval project tanlang:\n/select 1")
        return

    if len(context.args) < 2:
        await update.message.reply_text(
            "Format:\n/generate Yangi yoz sotuv"
        )
        return

    post_type = context.args[-1]
    topic = " ".join(context.args[:-1])
    project_id = user_sessions[user_id]

    try:
        response = requests.post(
            f"{API_URL}/generate/{project_id}",
            json={
                "topic": topic,
                "post_type": post_type
            }
        )

        if response.status_code != 200:
            await update.message.reply_text("⚠️ Xatolik yuz berdi.")
            return

        data = response.json()

        result = data.get("result")

        if not result:
            await update.message.reply_text("Natija topilmadi.")
            return

        await update.message.reply_text(result)

    except:
        await update.message.reply_text("⚠️ Backend bilan aloqa yo‘q.")

# ================= UNKNOWN MESSAGE =================

async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Noto‘g‘ri buyruq ❌\n\n"
        "Komandalar:\n"
        "/projects\n"
        "/select <id>\n"
        "/generate <topic> <post_type>"
    )

# ================= APP =================

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("projects", projects))
app.add_handler(CommandHandler("select", select))
app.add_handler(CommandHandler("generate", generate))

# ❗ Eng oxirgi handler bo‘lishi kerak
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown))

print("Bot ishlayapti 🚀")
app.run_polling()
