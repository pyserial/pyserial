import io
import unittest

from serial.tools import hexlify_codec


class TestEmptyHexDecode(unittest.TestCase):
    def test_empty_input(self):
        codec = hexlify_codec.getregentry()
        self.assertEqual(codec.decode(memoryview(b'')), ('', 0))
        self.assertEqual(codec.streamreader(io.BytesIO()).read(), '')

    def test_empty_chunks(self):
        decoder = hexlify_codec.IncrementalDecoder()
        chunks = [b'', b'\x01', b'', b'\xff']
        result = ''.join(decoder.decode(chunk) for chunk in chunks)
        self.assertEqual(result + decoder.decode(b'', final=True), '01 FF ')
