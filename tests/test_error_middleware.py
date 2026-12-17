import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock

from telebot.async_telebot import AsyncTeleBot
from telebot.types import CallbackQuery, Message, Update

from Middleware import ErrorHandlingMiddleware, format_error_message


class TestErrorHandlingMiddleware(unittest.IsolatedAsyncioTestCase):
    async def test_no_exception_does_nothing(self) -> None:
        bot = SimpleNamespace(
            send_message=AsyncMock(),
            answer_callback_query=AsyncMock(),
        )
        mw = ErrorHandlingMiddleware(bot)
        msg = SimpleNamespace(spec=Message, chat=SimpleNamespace(id=123))

        await mw.post_process(msg, {}, None)

        bot.send_message.assert_not_awaited()
        bot.answer_callback_query.assert_not_awaited()

    async def test_message_exception_sends_error_text(self) -> None:
        bot = SimpleNamespace(
            send_message=AsyncMock(),
            answer_callback_query=AsyncMock(),
        )
        mw = ErrorHandlingMiddleware(bot)
        msg = Message.de_json(
            {
                "message_id": 1,
                "date": 1700000000,
                "chat": {"id": 456, "type": "private"},
                "text": "/schedule",
            }
        )

        await mw.post_process(msg, {}, RuntimeError("boom"))

        bot.send_message.assert_awaited_once_with(456, format_error_message(RuntimeError("boom")))
        bot.answer_callback_query.assert_not_awaited()

    async def test_callback_query_exception_answers_and_sends_text(self) -> None:
        bot = SimpleNamespace(
            send_message=AsyncMock(),
            answer_callback_query=AsyncMock(),
        )
        mw = ErrorHandlingMiddleware(bot)
        call = CallbackQuery.de_json(
            {
                "id": "cb_1",
                "from": {"id": 789, "is_bot": False, "first_name": "Test"},
                "chat_instance": "ci_1",
                "data": "sec_act:test",
                "message": {
                    "message_id": 2,
                    "date": 1700000000,
                    "chat": {"id": 789, "type": "private"},
                },
            }
        )

        await mw.post_process(call, {}, TimeoutError("timed out"))

        bot.answer_callback_query.assert_awaited_once_with(
            "cb_1",
            text="⚠️ Произошёл сбой. Попробуйте позже.",
            show_alert=False,
        )
        bot.send_message.assert_awaited_once_with(789, format_error_message(TimeoutError("timed out")))

    async def test_send_message_failure_is_suppressed(self) -> None:
        bot = SimpleNamespace(
            send_message=AsyncMock(side_effect=RuntimeError("tg down")),
            answer_callback_query=AsyncMock(),
        )
        mw = ErrorHandlingMiddleware(bot)
        msg = Message.de_json(
            {
                "message_id": 3,
                "date": 1700000000,
                "chat": {"id": 111, "type": "private"},
                "text": "/help",
            }
        )

        await mw.post_process(msg, {}, ValueError("bad value"))

        bot.send_message.assert_awaited_once()

    async def test_async_telebot_integration_catches_handler_error(self) -> None:
        bot = AsyncTeleBot("123456:TEST_TOKEN", validate_token=False)
        bot.send_message = AsyncMock()
        bot.answer_callback_query = AsyncMock()
        bot.setup_middleware(ErrorHandlingMiddleware(bot))

        self.assertEqual(len(bot.middlewares), 1)

        @bot.message_handler(commands=["fail"])
        async def fail_handler(message: Message) -> None:
            raise RuntimeError("unexpected failure")

        @bot.callback_query_handler(func=lambda c: c.data == "fail_cb")
        async def fail_cb_handler(call: CallbackQuery) -> None:
            raise ConnectionError("network lost")

        msg_update = Update.de_json(
            {
                "update_id": 1,
                "message": {
                    "message_id": 10,
                    "date": 1700000000,
                    "chat": {"id": 555, "type": "private"},
                    "from": {"id": 555, "is_bot": False, "first_name": "User"},
                    "text": "/fail",
                    "entities": [{"offset": 0, "length": 5, "type": "bot_command"}],
                },
            }
        )
        await bot.process_new_updates([msg_update])
        bot.send_message.assert_awaited_once_with(555, format_error_message(RuntimeError("unexpected failure")))

        bot.send_message.reset_mock()

        cb_update = Update.de_json(
            {
                "update_id": 2,
                "callback_query": {
                    "id": "cb_err",
                    "from": {"id": 555, "is_bot": False, "first_name": "User"},
                    "chat_instance": "ci_2",
                    "data": "fail_cb",
                    "message": {
                        "message_id": 11,
                        "date": 1700000000,
                        "chat": {"id": 555, "type": "private"},
                    },
                },
            }
        )
        await bot.process_new_updates([cb_update])
        bot.answer_callback_query.assert_awaited_once_with(
            "cb_err",
            text="⚠️ Произошёл сбой. Попробуйте позже.",
            show_alert=False,
        )
        bot.send_message.assert_awaited_once_with(555, format_error_message(ConnectionError("network lost")))
