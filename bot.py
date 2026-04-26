import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from telegram.constants import ParseMode

TOKEN = "8644384412:AAFi1bGQdE9dm9rLnCi51lvpLaXphdUyx0s"

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

REQUIRED_CHANNELS = [
    {
        "name": "Темки",
        "url": "https://t.me/+X6hEJTznwuc4NWIy",
        "chat_id": "@temki_channel"
    },
    {
        "name": "Телки",
        "url": "https://t.me/+ZAmRG9tQciU0MTNi",
        "chat_id": "@telki_channel"
    },
    {
        "name": "Льготы",
        "url": "https://t.me/+sqs0iLp5T49iNDEy",
        "chat_id": "@lgoti_channel"
    }
]


async def check_subscription(user_id: int, context: ContextTypes.DEFAULT_TYPE) -> bool:
    for channel in REQUIRED_CHANNELS:
        try:
            member = await context.bot.get_chat_member(
                chat_id=channel["chat_id"],
                user_id=user_id
            )

            if member.status in ["left", "kicked"]:
                return False

        except Exception as e:
            logger.error(f"Ошибка проверки подписки {channel['name']}: {e}")
            return False

    return True


def subscription_keyboard():
    keyboard = []

    for channel in REQUIRED_CHANNELS:
        keyboard.append([
            InlineKeyboardButton(f"📢 {channel['name']}", url=channel["url"])
        ])

    keyboard.append([
        InlineKeyboardButton("✅ Проверить подписку", callback_data="check_subscription")
    ])

    return InlineKeyboardMarkup(keyboard)


async def send_subscription_required(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "❗️ Чтобы пользоваться ботом, подпишись на 3 канала:\n\n"
        "📌 Темки\n"
        "📌 Телки\n"
        "📌 Льготы\n\n"
        "После подписки нажми кнопку «✅ Проверить подписку»."
    )

    if update.callback_query:
        await update.callback_query.edit_message_text(
            text=text,
            reply_markup=subscription_keyboard(),
            parse_mode=ParseMode.HTML
        )
    else:
        await update.message.reply_text(
            text=text,
            reply_markup=subscription_keyboard(),
            parse_mode=ParseMode.HTML
        )


def main_keyboard():
    keyboard = [
        [InlineKeyboardButton("🚀 Начать пользоваться ботом", callback_data="start_bot")]
    ]
    return InlineKeyboardMarkup(keyboard)


async def main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "✅ Доступ открыт!\n\n"
        "Теперь ты можешь пользоваться ботом."
    )

    if update.callback_query:
        await update.callback_query.edit_message_text(
            text=text,
            reply_markup=main_keyboard(),
            parse_mode=ParseMode.HTML
        )
    else:
        await update.message.reply_text(
            text=text,
            reply_markup=main_keyboard(),
            parse_mode=ParseMode.HTML
        )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if not await check_subscription(user_id, context):
        await send_subscription_required(update, context)
        return

    await main_menu(update, context)


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    data = query.data

    if data == "check_subscription":
        if await check_subscription(user_id, context):
            await query.edit_message_text(
                "✅ Подписка подтверждена!",
                parse_mode=ParseMode.HTML
            )
            await main_menu(update, context)
        else:
            await query.answer(
                "❌ Ты подписался не на все каналы!",
                show_alert=True
            )
        return

    if not await check_subscription(user_id, context):
        await send_subscription_required(update, context)
        return

    if data == "start_bot":
        await query.edit_message_text(
            "🚀 Бот запущен. Добавь сюда свою основную логику.",
            parse_mode=ParseMode.HTML
        )


def main():
    application = Application.builder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(handle_callback))

    print("Бот запущен")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()