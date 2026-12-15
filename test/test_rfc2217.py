#! /usr/bin/env python
#
# This file is part of pySerial - Cross platform serial port support for Python
# (C) 2015 Chris Liechti <cliechti@gmx.net>
#
# SPDX-License-Identifier:    BSD-3-Clause
"""\
Test RFC 2217 related functionality.
"""

import socket
import threading
import unittest
import serial
import serial.rfc2217
from serial.rfc2217 import (
    IAC, SB, SE, WILL, WONT, DO, DONT, COM_PORT_OPTION, SERVER_SET_CONTROL)


class FakeServer(threading.Thread):
    """\
    Minimal RFC 2217 server: agrees to every Telnet option and answers each
    COM-PORT-OPTION request with the value requested.  Like ser2net, it can
    also send answers nobody asked for: `early` before the first request,
    `repeat` again after each answer.
    """

    def __init__(self, early=b'', repeat=False):
        super(FakeServer, self).__init__()
        self.daemon = True
        self.early = early
        self.repeat = repeat
        self.listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.listener.bind(('127.0.0.1', 0))
        self.listener.listen(1)
        self.port = self.listener.getsockname()[1]

    def run(self):
        conn, _ = self.listener.accept()
        self.listener.close()
        with conn:
            conn.sendall(self.early)
            buf = b''
            while True:
                data = conn.recv(4096)
                if not data:
                    return
                buf += data
                while buf:
                    if buf[:1] != IAC:
                        buf = buf[1:]
                        continue
                    if len(buf) < 3:
                        break
                    cmd, opt = buf[1:2], buf[2:3]
                    if cmd in (WILL, WONT, DO, DONT):
                        reply = {WILL: DO, DO: WILL, WONT: DONT, DONT: WONT}[cmd]
                        conn.sendall(IAC + reply + opt)
                        buf = buf[3:]
                    elif cmd == SB:
                        end = buf.find(IAC + SE)
                        if end < 0:
                            break
                        sub, buf = buf[2:end], buf[end + 2:]
                        if sub[:1] == COM_PORT_OPTION:
                            # server answers are the request code + 100
                            code = bytes([sub[1] + 100])
                            answer = IAC + SB + COM_PORT_OPTION + code + sub[2:] + IAC + SE
                            conn.sendall(answer * (2 if self.repeat else 1))
                    else:
                        buf = buf[2:]


class Test_RFC2217(unittest.TestCase):
    """Test RFC 2217 related functionality"""

    def test_failed_connection(self):
        # connection to closed port
        s = serial.serial_for_url('rfc2217://127.99.99.99:2217', do_not_open=True)
        self.assertRaises(serial.SerialException, s.open)
        self.assertFalse(s.is_open)
        s.close()  # no errors expected
        # invalid address
        s = serial.serial_for_url('rfc2217://127goingtofail', do_not_open=True)
        self.assertRaises(serial.SerialException, s.open)
        self.assertFalse(s.is_open)
        s.close()  # no errors expected
        # close w/o open is also OK
        s = serial.serial_for_url('rfc2217://irrelevant', do_not_open=True)
        self.assertFalse(s.is_open)
        s.close()  # no errors expected

    def _open_and_use(self, server):
        server.start()
        s = serial.serial_for_url('rfc2217://127.0.0.1:{}'.format(server.port),
                                  baudrate=115200, timeout=1)
        try:
            s.rts = False
            s.dtr = False
            s.reset_input_buffer()
            s.baudrate = 9600
        finally:
            s.close()

    def test_answers(self):
        self._open_and_use(FakeServer())

    def test_unrequested_answer_before_request(self):
        # an answer to SET_CONTROL before the client sent one must not kill
        # the reader thread (it used to raise TypeError in check_answer)
        early = IAC + SB + COM_PORT_OPTION + SERVER_SET_CONTROL + b'\x0b' + IAC + SE
        self._open_and_use(FakeServer(early=early))

    def test_repeated_answers(self):
        self._open_and_use(FakeServer(repeat=True))


if __name__ == '__main__':
    import sys
    sys.stdout.write(__doc__)
    sys.stdout.write("Testing connection on localhost\n")
    sys.argv[1:] = ['-v']
    # When this module is executed from the command-line, it runs all its tests
    unittest.main()
