"""EOF should cancel port selection just like Ctrl-C."""
import contextlib
import io
import subprocess
import sys
import unittest
from unittest.mock import patch

import serial
# Port-selection tests do not use codecs. Avoid changing the process-wide
# registry used by the separate hexlify codec tests.
with patch('codecs.register'):
    from serial.tools import miniterm


class TestPortSelectionCancellation(unittest.TestCase):
    def test_cli_eof(self):
        result = subprocess.run(
            [sys.executable, '-m', 'serial.tools.miniterm'],
            input='', text=True, capture_output=True, timeout=5)
        self.assertEqual(result.returncode, 2)
        self.assertIn('user aborted and port is not given', result.stderr)
        self.assertNotIn('Traceback', result.stderr)

    def test_cli_keyboard_interrupt(self):
        with patch.object(sys, 'argv', ['miniterm']), \
                patch.object(miniterm, 'raw_input', side_effect=KeyboardInterrupt), \
                patch.object(miniterm, 'comports', return_value=[]), \
                contextlib.redirect_stderr(io.StringIO()) as output:
            with self.assertRaises(SystemExit) as error:
                miniterm.main()
        self.assertEqual(error.exception.code, 2)
        self.assertIn('user aborted and port is not given', output.getvalue())

    def test_change_port_cancel_preserves_connection(self):
        for error in (EOFError, KeyboardInterrupt):
            with self.subTest(error=error.__name__), \
                    serial.serial_for_url('loop://', timeout=1) as port:
                terminal = object.__new__(miniterm.Miniterm)
                terminal.serial = port
                terminal.console = contextlib.nullcontext()
                with patch.object(miniterm, 'raw_input', side_effect=error), \
                        patch.object(miniterm, 'comports', return_value=[]), \
                        contextlib.redirect_stderr(io.StringIO()):
                    terminal.change_port()
                self.assertIs(terminal.serial, port)
                self.assertTrue(port.is_open)
                port.write(b'still connected')
                self.assertEqual(port.read(15), b'still connected')

    def test_number_and_name_selection(self):
        for entered, expected in [('1', '/dev/test'), ('loop://', 'loop://')]:
            with self.subTest(entered=entered), \
                    patch.object(miniterm, 'raw_input', return_value=entered), \
                    patch.object(miniterm, 'comports', return_value=[('/dev/test', 'Test', '')]), \
                    contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(miniterm.ask_for_port(), expected)


if __name__ == '__main__':
    unittest.main()
