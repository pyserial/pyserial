import io
import unittest

from serial.urlhandler.protocol_spy import FormatRaw


class TestRawTrace(unittest.TestCase):
    def test_binary_payload_and_split_utf8(self):
        sink = io.BytesIO()
        output = io.TextIOWrapper(sink, encoding="utf-8")
        formatter = FormatRaw(output, False)
        formatter.rx(b"\xff\x00\r\n")
        formatter.tx(b"\xc3")
        formatter.tx(b"\xa9")
        self.assertEqual(sink.getvalue(), b"\xff\x00\r\n\xc3\xa9")

    def test_binary_output_with_color(self):
        sink = io.BytesIO()
        formatter = FormatRaw(sink, True)
        formatter.rx(b"\x80")
        formatter.tx(b"\x81")
        self.assertEqual(sink.getvalue(), b"\x1b[32m\x80\x1b[31m\x81")

    def test_text_only_stderr(self):
        sink = io.StringIO()
        formatter = FormatRaw(sink, False)
        formatter.tx(b"ok")
        self.assertEqual(sink.getvalue(), "ok")
