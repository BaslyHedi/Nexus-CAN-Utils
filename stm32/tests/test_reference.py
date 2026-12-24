#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Hedi Basly
#
# File:      stm32/tests/test_reference.py
# Brief:     Checks the reference hand-off records: python3 -m unittest discover -s stm32/tests
# Element:   none, the contract between the bootloader and the application
# Decisions: SW-18, SW-22
#
# The records are read here with the layout of SW-18 written out again, apart from the C struct.

import re
import struct
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REFERENCE = (ROOT / 'reference' / 'nexus_stm32_reference' / 'hand_off.h').read_text(encoding='utf-8')
CONTRACT = (ROOT / 'include' / 'nexus_stm32' / 'hand_off.h').read_text(encoding='utf-8')


def reference(name):
    """The server, the path and the bytes of a record, from the header."""
    server = int(re.search(rf'_{name.upper()}_SERVER (\d+)', REFERENCE).group(1))
    text = re.search(rf'_{name.upper()}_PATH ((?:.*\\\n)*.*)', REFERENCE).group(1)
    path = ''.join(re.findall(r'"([^"]*)"', text)).encode('ascii')
    body = re.search(rf'nexus_reference_{name}\[268\] = \{{(.*?)\}}', REFERENCE, re.DOTALL).group(1)
    return server, path, bytes(int(value, 16) for value in re.findall(r'0x([0-9A-F]{2})', body))


class Reference(unittest.TestCase):
    def test_each_record_follows_the_layout(self):
        magic = int(re.search(r'NEXUS_HANDOFF_MAGIC (0x[0-9A-F]+)', CONTRACT).group(1), 16)
        for name in ('short', 'long'):
            with self.subTest(name):
                server, path, record = reference(name)
                self.assertEqual(len(record), 268)
                fields = struct.unpack('<IBBH256sI', record)
                self.assertEqual(fields[:4], (magic, server, len(path), 0))
                self.assertEqual(fields[4], path.ljust(256, b'\0'))
                self.assertEqual(fields[5], zlib.crc32(record[:264]))

    def test_the_long_path_is_the_longest(self):
        self.assertEqual(len(reference('long')[1]), 255)


if __name__ == '__main__':
    unittest.main()
