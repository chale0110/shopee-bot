"""Telegram notification module."""
import asyncio
from loguru import logger

try:
    from telegram import Bot
    from telegram.error import TelegramError
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False


class Notifier:
    """Send notifications via Telegram."""

    def __init__(self, config: dict):
        self.config = config
        self.bot_token = config.get("telegram", {}).get("bot_token", "")
        self.chat_id = config.get("telegram", {}).get("chat_id", "")
        self._bot = None
        self._enabled = bool(self.bot_token and self.chat_id and TELEGRAM_AVAILABLE)

        if not self._enabled:
            logger.warning("Telegram not configured or python-telegram-bot not installed")

    async def _ensure_bot(self):
        if self._bot is None and self._enabled:
            self._bot = Bot(token=self.bot_token)

    async def send(self, message: str, parse_mode: str = "HTML") -> bool:
        """Send a plain text message."""
        if not self._enabled:
            logger.info(f"[NOTIFY] {message}")
            return False

        await self._ensure_bot()
        try:
            await self._bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode=parse_mode
            )
            logger.info(f"Telegram sent: {message[:80]}...")
            return True
        except TelegramError as e:
            logger.error(f"Telegram send failed: {e}")
            return False

    async def notify_unmatched(self, customer_name: str, message: str,
                                message_id: str = "") -> bool:
        """Notify about unmatched customer message that needs manual reply."""
        text = (
            f"<b>Unmatched Message</b>\n"
            f"Customer: {customer_name}\n"
            f"Message: {message}\n"
            f"ID: {message_id}\n\n"
            f"Reply with <code>/reply {message_id} YOUR_REPLY</code>"
        )
        return await self.send(text)

    async def notify_status(self, status: str) -> bool:
        """Send status update."""
        text = f"<b>Shopee Bot Status</b>\n{status}"
        return await self.send(text)

    async def notify_error(self, module: str, error: str) -> bool:
        """Send error notification."""
        text = f"<b>Error</b>\nModule: {module}\n{error}"
        return await self.send(text)

    def send_sync(self, message: str) -> bool:
        """Synchronous send wrapper."""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        return loop.run_until_complete(self.send(message))

    def notify_unmatched_sync(self, customer_name: str, message: str,
                               message_id: str = "") -> bool:
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        return loop.run_until_complete(
            self.notify_unmatched(customer_name, message, message_id)
        )

    def notify_error_sync(self, module: str, error: str) -> bool:
        """Synchronous error notification."""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        return loop.run_until_complete(self.notify_error(module, error))
