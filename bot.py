import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from aiogram_tonconnect import TonConnectContext, TonConnectEvent, TonConnectRouter, setup_tonconnect
from ton_connect.models import Wallet

# --- НАСТРОЙКИ ---
BOT_TOKEN = "9084215320:AAHFJCajOI_uEw3a5qUxchcad5NWRo9XKfU"
MANIFEST_URL = "https://tuanahihi.github.io/tuanahihi/tonconnect-manifest.json" 
RECEIVER_ADDRESS = "UQDJ7GQoBA3jKeQMLpmFXY8MyUvXrdNII7a8KCnHUEwmKzS3"

dp = Dispatcher()
router = TonConnectRouter()

@dp.message(CommandStart())
async def start_handler(message: Message, tc: TonConnectContext) -> None:
    await tc.connect()

@router.connect()
async def wallet_connected(event: TonConnectEvent, wallet: Wallet | None) -> None:
    if not wallet:
        await event.message.edit_text("Кошелёк не подключён.")
        return
    
    builder = InlineKeyboardBuilder()
    builder.button(text="💎 Оплатить 1 TON", callback_data="pay_1_ton")
    
    await event.message.edit_text(
        "✅ Кошелёк подключён!\n\nНажмите кнопку ниже для оплаты.",
        reply_markup=builder.as_markup()
    )

@dp.callback_query(F.data == "pay_1_ton")
async def send_payment_request(callback: CallbackQuery, tc: TonConnectContext) -> None:
    try:
        await tc.send_transaction(
            valid_until=600,
            messages=[{
                "address": RECEIVER_ADDRESS,
                "amount": str(1 * 10**9), # 1 TON в нанотонах
                "payload": "" 
            }]
        )
        await callback.message.edit_text("📝 Запрос отправлен в кошелёк.")
    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {e}")

async def main() -> None:
    bot = Bot(BOT_TOKEN)
    dp.include_router(router)
    setup_tonconnect(dp, bot, manifest_url=MANIFEST_URL)
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
