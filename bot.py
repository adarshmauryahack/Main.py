import os
import json
import asyncio

import requests
from bs4 import BeautifulSoup
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.environ["9095540947:AAGBKkPuHqqcufY2g_OtRfXBVm8C1W-mO74"]

BASE_URL = "https://proxyearth.site/"

# Network tab se mila actual search request URL yahan daalein.
# Homepage URL hi endpoint ho bhi sakta hai, lekin ye confirm karna hoga.
LOOKUP_URL = "https://proxyearth.site/YOUR_SEARCH_ENDPOINT"

# "mobile" sirf example hai. Actual form field ka naam daalein.
NUMBER_FIELD = "mobile"

# Result jis HTML element me aata hai uska CSS selector daalein.
# Example: ".result", "#result", ".card-body"
# Agar pata na ho to None rakhein.
RESULT_SELECTOR = None


def clean_text(value):
    return "\n".join(
        line.strip()
        for line in value.splitlines()
        if line.strip()
    )


def lookup_number(number):
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0 Safari/537.36"
        )
    }

    with requests.Session() as session:
        session.headers.update(headers)

        # Kuch websites ke liye cookies/session banana zaroori hota hai.
        session.get(BASE_URL, timeout=20)

        response = session.post(
            LOOKUP_URL,
            data={NUMBER_FIELD: number},
            headers={"Referer": BASE_URL},
            timeout=30,
        )
        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "").lower()

        # Agar website JSON response deti hai:
        if "application/json" in content_type:
            data = response.json()
            return json.dumps(data, ensure_ascii=False, indent=2)

        # Agar website HTML response deti hai:
        soup = BeautifulSoup(response.text, "html.parser")

        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()

        if RESULT_SELECTOR:
            result_element = soup.select_one(RESULT_SELECTOR)
            if result_element is None:
                return "Result mila, lekin result selector update karna hoga."
            text = result_element.get_text("\n", strip=True)
        else:
            # Temporary fallback: poori page ka text return karega.
            # Exact result ke liye RESULT_SELECTOR set karna better hai.
            text = soup.get_text("\n", strip=True)

        text = clean_text(text)

        if not text:
            return "Is number ki koi information nahi mili."

        if "captcha" in text.lower():
            return (
                "Website ne CAPTCHA mangaya hai. "
                "Iske liye official API ya browser automation chahiye ho sakta hai."
            )

        return text


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Namaste! 10-digit mobile number bhejein.\n"
        "Example: 9876543210"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    number = update.message.text.strip().replace(" ", "")

    # India ke 10-digit number ke liye basic validation.
    # Zaroorat ke hisaab se country code validation change kar sakte hain.
    if not number.isdigit() or len(number) != 10:
        await update.message.reply_text(
            "Kripya sirf valid 10-digit mobile number bhejein."
        )
        return

    waiting_message = await update.message.reply_text(
        "Information search ki ja rahi hai, please wait..."
    )

    try:
        # requests blocking hai, isliye Telegram bot block na ho.
        result = await asyncio.to_thread(lookup_number, number)

        # Telegram message limit se bachne ke liye chunks me bhejein.
        await waiting_message.delete()

        for index in range(0, len(result), 3900):
            await update.message.reply_text(result[index:index + 3900])

    except requests.Timeout:
        await waiting_message.edit_text(
            "Website ne time par response nahi diya. Dobara try karein."
        )
    except requests.HTTPError as error:
        status = error.response.status_code if error.response else "unknown"
        await waiting_message.edit_text(
            f"Website se response error aaya: HTTP {status}"
        )
    except Exception as error:
        print("Lookup error:", repr(error))
        await waiting_message.edit_text(
            "Search me problem aa gayi. Baad me dobara try karein."
        )


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    print("Bot started...")
    app.run_polling()


if __name__ == "__main__":
    main()
