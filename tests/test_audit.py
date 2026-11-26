"""Offline audit: run with python -m unittest discover -s tests -v.

Regression tests for safety guarantees found during the audit.
No live Telegram requests, screenshots, clipboard writes or shell execution.
"""
import sys
import inspect
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bot
import antigravity_bridge as bridge
import system_tools
from telegram_client import TelegramClient, split_message_chunks


class OfflineAsyncCase(unittest.TestCase):
    """Drive mocked coroutines without creating Windows event-loop sockets."""
    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        for name, method in list(vars(cls).items()):
            if name.startswith('test_') and inspect.iscoroutinefunction(method):
                def run(self, method=method):
                    async def direct(func, *args, **kwargs):
                        return func(*args, **kwargs)
                    with patch.object(bot.asyncio, 'to_thread', side_effect=direct):
                        coro = method(self)
                        try:
                            while True:
                                coro.send(None)
                        except StopIteration:
                            pass
                        finally:
                            coro.close()
                setattr(cls, name, run)


class HandlerAudit(OfflineAsyncCase):
    def state(self, allowed):
        return dict(allowed_ids=set(allowed), mode='gui', window_title='Antigravity',
                    auto_screen=False, screen_delay=1)

    def client(self):
        return SimpleNamespace(send_message=AsyncMock(return_value=True),
                               send_chat_action=AsyncMock(), send_photo=AsyncMock())

    async def test_unpaired_exec_must_not_claim_owner_or_execute(self):
        state = self.state([])
        message = {'chat': {'id': 999}, 'from': {'id': 999}, 'text': '/exec whoami'}
        with patch.object(bot, 'save_config'), patch.object(bot, 'execute_shell', return_value='mock') as shell:
            await bot.handle_message(message, self.client(), {}, state)
        self.assertEqual((state['allowed_ids'], shell.call_count), (set(), 0))

    async def test_unauthorized_exec_never_runs(self):
        message = {'chat': {'id': 999}, 'from': {'id': 999}, 'text': '/exec whoami'}
        with patch.object(bot, 'execute_shell') as shell:
            await bot.handle_message(message, self.client(), {}, self.state([100]))
        shell.assert_not_called()

    async def test_invalid_mode_preserves_state(self):
        state = self.state([100])
        message = {'chat': {'id': 100}, 'from': {'id': 100}, 'text': '/mode invalid'}
        with patch.object(bot, 'save_config') as save:
            await bot.handle_message(message, self.client(), {}, state)
        self.assertEqual(state['mode'], 'gui')
        save.assert_not_called()

    async def test_authorized_exec_disabled_by_default(self):
        message = {'chat': {'id': 100}, 'from': {'id': 100}, 'text': '/exec whoami'}
        with patch.object(bot, 'execute_shell') as shell:
            await bot.handle_message(message, self.client(), {}, self.state([100]))
        shell.assert_not_called()

    async def test_authorized_exec_can_be_enabled(self):
        message = {'chat': {'id': 100}, 'from': {'id': 100}, 'text': '/exec whoami'}
        with patch.object(bot, 'execute_shell', return_value='mock') as shell:
            await bot.handle_message(message, self.client(), {'enable_exec': True}, self.state([100]))
        shell.assert_called_once_with('whoami')

    async def test_screenshot_cleaned_when_upload_raises(self):
        client = self.client()
        client.send_photo.side_effect = RuntimeError('upload failed')
        message = {'chat': {'id': 100}, 'from': {'id': 100}, 'text': '/screen'}
        with patch.object(bot, 'capture_screenshot', return_value='mock.png'), \
             patch.object(bot.os.path, 'exists', return_value=True), \
             patch.object(bot, '_safe_remove') as remove:
            with self.assertRaises(RuntimeError):
                await bot.handle_message(message, client, {}, self.state([100]))
        remove.assert_called_once_with('mock.png')


class GuiAudit(unittest.TestCase):
    def test_missing_target_does_not_fall_back_to_other_ide(self):
        with patch.object(bridge, 'WIN32_AVAILABLE', True), \
             patch.object(bridge, 'is_workstation_locked', return_value=False), \
             patch.object(bridge, 'list_matching_windows', return_value=[]) as windows:
            self.assertFalse(bridge.send_to_antigravity_gui('hello')[0])
        windows.assert_called_once_with('Antigravity')

    def test_multiple_windows_prevent_paste(self):
        with patch.object(bridge, 'WIN32_AVAILABLE', True), \
             patch.object(bridge, 'is_workstation_locked', return_value=False), \
             patch.object(bridge, 'list_matching_windows', return_value=[(1, 'a'), (2, 'b')]), \
             patch.object(bridge, 'set_clipboard_text') as clipboard:
            self.assertFalse(bridge.send_to_antigravity_gui('hello')[0])
        clipboard.assert_not_called()

    def test_wrong_foreground_must_prevent_paste(self):
        with patch.object(bridge, 'WIN32_AVAILABLE', True), \
             patch.object(bridge, 'is_workstation_locked', return_value=False), \
             patch.object(bridge, 'list_matching_windows', return_value=[(123, 'Antigravity')]), \
             patch.object(bridge, 'set_clipboard_text', return_value=True), \
             patch.object(bridge, 'bring_window_to_front'), \
             patch.object(bridge.win32gui, 'GetForegroundWindow', return_value=999), \
             patch.object(bridge.time, 'sleep'), \
             patch.object(bridge, 'simulate_paste_and_enter') as paste:
            result = bridge.send_to_antigravity_gui('hello', auto_screenshot=False)
        self.assertEqual((result[0], paste.call_count), (False, 0))


class ShellAudit(unittest.TestCase):
    def test_nonzero_exit_without_output_is_not_success(self):
        with patch.object(system_tools.subprocess, 'run', return_value=SimpleNamespace(
                stdout=b'', stderr=b'', returncode=1)):
            result = system_tools.execute_shell('exit 1')
        self.assertNotIn('успешно', result)

    def test_stderr_is_reported(self):
        with patch.object(system_tools.subprocess, 'run', return_value=SimpleNamespace(
                stdout=b'ok', stderr=b'problem', returncode=1)):
            result = system_tools.execute_shell('mock')
        self.assertIn('problem', result)


class TelegramAudit(OfflineAsyncCase):
    async def test_markdown_error_falls_back_to_plain_text(self):
        client = TelegramClient('fake')
        client.client = SimpleNamespace(post=AsyncMock(side_effect=[
            MagicMock(json=lambda: {'ok': False, 'error_code': 400, 'description': "Bad Request: can't parse entities"}),
            MagicMock(json=lambda: {'ok': True})]))
        self.assertTrue(await client.send_message(100, '*broken'))
        self.assertEqual(client.client.post.await_count, 2)
        self.assertNotIn('parse_mode', client.client.post.call_args.kwargs['json'])

    async def test_rate_limit_respects_retry_after(self):
        client = TelegramClient('fake')
        client.client = SimpleNamespace(post=AsyncMock(return_value=MagicMock(json=lambda: {
            'ok': False, 'error_code': 429, 'parameters': {'retry_after': 7}})))
        with patch('telegram_client.asyncio.sleep', new_callable=AsyncMock) as sleep:
            await client.send_message(100, 'hello')
        sleep.assert_awaited_with(7)
        self.assertEqual(client.client.post.await_count, 3)
        self.assertEqual(sleep.await_count, 2)

    async def test_forbidden_is_not_retried_as_markdown_error(self):
        client = TelegramClient('fake')
        client.client = SimpleNamespace(post=AsyncMock(return_value=MagicMock(json=lambda: {
            'ok': False, 'error_code': 403, 'description': 'Forbidden'})))
        self.assertFalse(await client.send_message(100, 'hello'))
        self.assertEqual(client.client.post.await_count, 1)

    def test_exception_redacts_token(self):
        client = TelegramClient('123:SECRET')
        self.assertNotIn('123:SECRET', client._safe_error(RuntimeError(client.base_url)))

    async def test_network_failure_returns_false(self):
        client = TelegramClient('fake')
        client.client = SimpleNamespace(post=AsyncMock(side_effect=RuntimeError('offline')))
        self.assertFalse(await client.send_message(100, 'hello'))

    def test_long_unicode_chunks_stay_bounded(self):
        chunks = split_message_chunks('Привет 👋\n' * 2000)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(0 < len(c) <= 3850 for c in chunks))
