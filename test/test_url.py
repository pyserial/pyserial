#! /usr/bin/env python
#
# This file is part of pySerial - Cross platform serial port support for Python
# (C) 2001-2015 Chris Liechti <cliechti@gmx.net>
#
# SPDX-License-Identifier:    BSD-3-Clause
"""\
Some tests for the serial module.
Part of pySerial (https://github.com/pyserial/pyserial)  (C)2001-2011 cliechti@gmx.net

Intended to be run on different platforms, to ensure portability of
the code.

Cover some of the aspects of serial_for_url and the extension mechanism.
"""

import unittest
import serial


class Test_URL(unittest.TestCase):
    """Test serial_for_url"""

    def test_loop(self):
        """loop interface"""
        serial.serial_for_url('loop://', do_not_open=True)

    def test_bad_url(self):
        """invalid protocol specified"""
        self.assertRaises(ValueError, serial.serial_for_url, "imnotknown://")

    def test_hwgrep_n_first(self):
        """hwgrep:// option n=1 must select the first match (documented),
        not be rejected as out of range."""
        from serial.urlhandler import protocol_hwgrep
        handler = protocol_hwgrep.Serial(None)
        # Use a regexp that matches no real port so that option parsing must
        # complete and the handler then reports "no ports found" via a
        # SerialException -- NOT a ValueError from the option check.
        bogus = 'hwgrep://__pyserial_no_such_port__&n={}'
        with self.assertRaises(serial.SerialException) as ctx:
            handler.from_url(bogus.format(1))
        self.assertNotIsInstance(ctx.exception, ValueError)
        # n=0 is still invalid and must be rejected with a ValueError.
        self.assertRaises(ValueError, handler.from_url, bogus.format(0))

    def test_custom_url(self):
        """custom protocol handlers"""
        # it's unknown
        self.assertRaises(ValueError, serial.serial_for_url, "test://")
        # add search path
        serial.protocol_handler_packages.append('handlers')
        # now it should work
        serial.serial_for_url("test://")
        # remove our handler again
        serial.protocol_handler_packages.remove('handlers')
        # so it should not work anymore
        self.assertRaises(ValueError, serial.serial_for_url, "test://")


if __name__ == '__main__':
    import sys
    sys.stdout.write(__doc__)
    sys.argv[1:] = ['-v']
    # When this module is executed from the command-line, it runs all its tests
    unittest.main()
