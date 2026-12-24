"""Run with: python3 -m unittest discover -s generator/tests"""
import copy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import generate


class Validation(unittest.TestCase):
    def setUp(self):
        self.matrix = generate.load(generate.MATRIX.read_text(encoding='utf-8'))

    def rejects(self, message, change):
        matrix = copy.deepcopy(self.matrix)
        change(matrix)
        with self.assertRaisesRegex(generate.MatrixError, message):
            generate.validate(matrix)

    def test_duplicate_ids(self):
        self.rejects('already used by stm32', lambda m: m['nodes']['frdm'].update(id=10))
        self.rejects('already used by', lambda m: m['services']['file_read'].update(id=405))

    def test_ranges(self):
        self.rejects('0 to 127', lambda m: m['nodes']['stm32'].update(id=128))
        self.rejects('0 to 8191', lambda m: m['subjects']['heartbeat'].update(id=8192))
        self.rejects('0 to 511', lambda m: m['services']['file_read'].update(id=512))
        self.rejects('not an integer', lambda m: m['nodes']['stm32'].update(id=True))

    def test_tool_ids(self):
        self.rejects('diagnostic tools', lambda m: m['nodes']['stm32'].update(id=126, tool=False) or
                     m['nodes'].pop('flashing_client'))
        self.rejects('diagnostic tools', lambda m: m['nodes']['bench_tool'].update(id=30))

    def test_heartbeat_limits(self):
        self.rejects('1 to 1000', lambda m: m['heartbeat'].update(period_ms=1001))
        self.rejects('3000', lambda m: m['heartbeat'].update(offline_timeout_ms=5000))

    def test_fields(self):
        self.rejects('missing id', lambda m: m['nodes']['stm32'].pop('id'))
        self.rejects('unknown rate', lambda m: m['bus'].update(rate=1))
        self.rejects('wrong form', lambda m: m.update(version='0.1'))
        self.rejects('wrong form', lambda m: m['services']['file_read'].update(type='uavcan.file.Read'))

    def test_key_written_twice(self):
        with self.assertRaisesRegex(generate.MatrixError, 'written twice'):
            generate.load('version: 0.1.0\nversion: 0.2.0\n')


class Header(unittest.TestCase):
    SOURCE = '''#include "nexus_can_matrix.h"
#include "nexus_can_matrix.h"
#if NEXUS_CAN_NODE_STM32 != 10 || NEXUS_CAN_SUBJECT_HEARTBEAT != 7509 || NEXUS_CAN_BITRATE != 500000
#error "wrong value"
#endif
#if NEXUS_CAN_VERSION_MAJOR != PIN_MAJOR
#error "wrong CAN matrix version"
#endif
const char *name = NEXUS_CAN_REGISTER_VERSION_APPLICATION;
'''

    def compile(self, compiler, suffix, standard, major):
        if not shutil.which(compiler):
            self.skipTest(f'{compiler} is not installed')
        matrix = generate.load(generate.MATRIX.read_text(encoding='utf-8'))
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, 'nexus_can_matrix.h').write_text(generate.header(matrix), encoding='utf-8')
            source = Path(folder, f'use{suffix}')
            source.write_text(self.SOURCE, encoding='utf-8')
            return subprocess.run([compiler, f'-std={standard}', '-Wall', '-Wextra', '-Werror', '-ffreestanding',
                                   f'-DPIN_MAJOR={major}', '-fsyntax-only', str(source)],
                                  capture_output=True, text=True)

    def test_c_and_cpp(self):
        for compiler, suffix, standard in (('gcc', '.c', 'c99'), ('g++', '.cpp', 'c++17')):
            with self.subTest(compiler):
                major = generate.load(generate.MATRIX.read_text(encoding='utf-8'))['version'].split('.')[0]
                result = self.compile(compiler, suffix, standard, major)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_a_version_mismatch_fails_the_build(self):
        result = self.compile('gcc', '.c', 'c99', 999)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('wrong CAN matrix version', result.stderr)


if __name__ == '__main__':
    unittest.main()
