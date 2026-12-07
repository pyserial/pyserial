import unittest
from unittest.mock import patch

import serial


class TestSendBreak(unittest.TestCase):
    def test_interrupt_releases_break(self):
        with serial.serial_for_url('loop://') as port:
            def interrupt(duration):
                self.assertTrue(port.break_condition)
                raise KeyboardInterrupt()

            with patch('serial.serialutil.time.sleep', side_effect=interrupt):
                with self.assertRaises(KeyboardInterrupt):
                    port.send_break()
            self.assertFalse(port.break_condition)

    def test_normal_break_releases_line(self):
        with serial.serial_for_url('loop://') as port:
            port.send_break(0)
            self.assertFalse(port.break_condition)
