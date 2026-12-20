import csv
import os
import random
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = os.environ["BOT_TOKEN"]
CSV_FILE = "बिना टाइटल वाली स्प्रेडशीट - शीट1.csv"


def load_questions():
    questions = []
    with open(CSV_FILE, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for raw_row in reader:
            row = {
                (k or "").strip().lower(): (v or "").strip()
                for k, v in raw_row.items()
            }
            options = [
                row.get("option1", ""),
                row.get("option2", ""),
                row.get("option3", ""),
                row.get("option4", ""),
            ]
            options = [o for o in options if o]
            ans_raw = row.get("answer", "1")
            ans_idx = int(ans_raw) - 1 if ans_raw.isdigit() else 0
            ans_idx = max(0, min(ans_idx, len(options) - 1))
            if row.get("question") and len(options) >= 2:
                questions.append({
                    "question": row["question"],
                    "options": options,
                    "answer": ans_idx,
                })
    return questions


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "नमस्ते! GK क्विज़ शुरू करने के लिए /quiz भेजें।"
    )


async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    questions = load_questions()
    if not questions:
        await update.message.reply_text("CSV फ़ाइल में सही प्रश्न नहीं मिले।")
        return
    q = random.choice(questions)
    await update.message.reply_poll(
        question=q["question"],
        options=q["options"],
        type="quiz",
        correct_option_id=q["answer"],
        is_anonymous=False,
    )


def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("quiz", quiz))
    app.run_polling()


if __name__ == "__main__":
    main()
