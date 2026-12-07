import array
import unittest

import serial


class TestReadInto(unittest.TestCase):
    def test_partial_read_into_wide_array(self):
        target = array.array('H', [0, 0])
        with serial.serial_for_url('loop://', timeout=0) as port:
            port.write(b'abc')
            self.assertEqual(port.readinto(target), 3)
        self.assertEqual(target.tobytes(), b'abc' + bytes(target.itemsize * 2 - 3))

    def test_readonly_destination_preserves_input(self):
        with serial.serial_for_url('loop://', timeout=0) as port:
            port.write(b'x')
            with self.assertRaises(TypeError):
                port.readinto(b' ')
            self.assertEqual(port.read(1), b'x')
