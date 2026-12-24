#!/usr/bin/env python3
"""Generate the C header and the Markdown table of the CAN matrix from matrix/nexus.yaml (SW-14).

    python3 generator/generate.py --check           # exits 1 when the matrix is wrong or docs/can-matrix.md is stale
    python3 generator/generate.py --write           # regenerates docs/can-matrix.md
    python3 generator/generate.py --header PATH     # writes the C header, which is not committed
    python3 generator/generate.py --tag v0.1.0      # exits 1 when the tag is not the version of the matrix

Needs PyYAML.
"""
import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
MATRIX = ROOT / 'matrix' / 'nexus.yaml'
TABLE = ROOT / 'docs' / 'can-matrix.md'

NODE_ID_MAX = 127        # Cyphal/CAN: 7 bits
SUBJECT_ID_MAX = 8191    # 13 bits
SERVICE_ID_MAX = 511     # 9 bits
UNREGULATED_SUBJECT_MAX = 6143
PRIORITY_MAX = 7
STATUS_CODE_MAX = 255
FIRST_FAILURE = 16        # a status code from here on is a failure
TOOL_IDS = (126, 127)    # reserved for diagnostic tools
HEARTBEAT_PERIOD_MAX_MS = 1000
HEARTBEAT_OFFLINE_MS = 3000

KEY = re.compile(r'[a-z][a-z0-9_]*')
VERSION = re.compile(r'(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)')
TYPE = re.compile(r'[A-Za-z_]\w*(\.[A-Za-z_]\w*)+\.\d+\.\d+')
ALIAS = re.compile(r'[A-Za-z][A-Za-z0-9-]*')
NODE_NAME = re.compile(r'[a-z0-9._-]{1,50}')
REGISTER = re.compile(r'[a-z][a-z0-9_]*(\.[a-z0-9_]+)+')


class MatrixError(Exception):
    pass


class Loader(yaml.SafeLoader):
    """SafeLoader that rejects a key written twice, where PyYAML keeps the last one silently."""

    def construct_mapping(self, node, deep=False):
        keys = [self.construct_object(k, deep=True) for k, _ in node.value]
        for key in keys:
            if keys.count(key) > 1:
                raise MatrixError(f'line {node.start_mark.line + 1}: "{key}" is written twice')
        return super().construct_mapping(node, deep)


def _fields(where, value, required, optional=()):
    if not isinstance(value, dict):
        raise MatrixError(f'{where}: expected a mapping')
    missing = [k for k in required if k not in value]
    unknown = [k for k in value if k not in required and k not in optional]
    if missing:
        raise MatrixError(f'{where}: missing {", ".join(missing)}')
    if unknown:
        raise MatrixError(f'{where}: unknown {", ".join(map(str, unknown))}')


def _integer(where, value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise MatrixError(f'{where}: {value!r} is not an integer from {low} to {high}')


def _text(where, value, pattern=None):
    if not isinstance(value, str) or not value or '\n' in value or '|' in value:
        raise MatrixError(f'{where}: expected one line of text without "|"')
    if pattern and not pattern.fullmatch(value):
        raise MatrixError(f'{where}: "{value}" has the wrong form')


def _entries(section, entries, required, unique, optional=()):
    if not isinstance(entries, dict) or not entries:
        raise MatrixError(f'{section}: expected at least one entry')
    seen = {}
    for key, entry in entries.items():
        where = f'{section}.{key}'
        _text(where, key, KEY)
        _fields(where, entry, required, optional)
        _text(f'{where}.description', entry['description'])
        value = entry[unique]
        if value in seen:
            raise MatrixError(f'{where}: {unique} {value} is already used by {seen[value]}')
        seen[value] = key


def validate(m):
    _fields('matrix', m, ('version', 'bus', 'heartbeat', 'nodes', 'subjects', 'messages', 'services', 'registers', 'status_codes'))
    _text('version', m['version'], VERSION)

    _fields('bus', m['bus'], ('protocol', 'bitrate', 'priority', 'timing'))
    if m['bus']['protocol'] != 'classic-can':
        raise MatrixError('bus.protocol: only classic-can is supported')
    _integer('bus.bitrate', m['bus']['bitrate'], 1, 1_000_000)
    _integer('bus.priority', m['bus']['priority'], 0, PRIORITY_MAX)
    timing = m['bus']['timing']
    _fields('bus.timing', timing, ('prop_seg', 'phase_seg1', 'phase_seg2', 'sjw'))
    # The narrowest limits of the classic CAN bit: ISO 11898-1 and the FlexCAN of the i.MX 91.
    for name, low, high in (('prop_seg', 1, 8), ('phase_seg1', 1, 8), ('phase_seg2', 2, 8), ('sjw', 1, 4)):
        _integer(f'bus.timing.{name}', timing[name], low, high)
    if timing['sjw'] > min(timing['phase_seg1'], timing['phase_seg2']):
        raise MatrixError('bus.timing.sjw: longer than a phase segment')

    _fields('heartbeat', m['heartbeat'], ('period_ms', 'offline_timeout_ms'))
    _integer('heartbeat.period_ms', m['heartbeat']['period_ms'], 1, HEARTBEAT_PERIOD_MAX_MS)
    _integer('heartbeat.offline_timeout_ms', m['heartbeat']['offline_timeout_ms'],
             HEARTBEAT_OFFLINE_MS, HEARTBEAT_OFFLINE_MS)

    _entries('nodes', m['nodes'], ('id', 'alias', 'name', 'description'), 'id', ('tool', 'can_clock'))
    names = [node['name'] for node in m['nodes'].values()]
    for key, node in m['nodes'].items():
        _integer(f'nodes.{key}.id', node['id'], 0, NODE_ID_MAX)
        _text(f'nodes.{key}.alias', node['alias'], ALIAS)
        _text(f'nodes.{key}.name', node['name'], NODE_NAME)
        if names.count(node['name']) > 1:
            raise MatrixError(f'nodes.{key}.name: "{node["name"]}" is used twice')
        if 'can_clock' in node:
            _integer(f'nodes.{key}.can_clock', node['can_clock'], 1, 200_000_000)
            if node['can_clock'] % (m['bus']['bitrate'] * quanta(m)):
                raise MatrixError(f'nodes.{key}.can_clock: no whole prescaler gives the bit rate')
        tool = node.get('tool', False)
        if type(tool) is not bool:
            raise MatrixError(f'nodes.{key}.tool: expected true or false')
        if tool != (node['id'] in TOOL_IDS):
            raise MatrixError(f'nodes.{key}: the IDs 126 and 127 are for diagnostic tools, and only for them')

    for section, high in (('subjects', SUBJECT_ID_MAX), ('services', SERVICE_ID_MAX)):
        ends = ('server', 'client') if section == 'services' else ()
        _entries(section, m[section], ('id', 'type', *ends, 'description'), 'id')
        for key, port in m[section].items():
            _integer(f'{section}.{key}.id', port['id'], 0, high)
            _text(f'{section}.{key}.type', port['type'], TYPE)
            for end in ends:
                where = f'{section}.{key}.{end}'
                if not isinstance(port[end], list) or not port[end]:
                    raise MatrixError(f'{where}: expected a list of nodes')
                for node in port[end]:
                    if node not in m['nodes']:
                        raise MatrixError(f'{where}: "{node}" is not a node')

    if 'heartbeat' not in m['subjects']:
        raise MatrixError('subjects: missing heartbeat')

    _entries('messages', m['messages'], ('id', 'type', 'from', 'to', 'period_ms', 'description'), 'id')
    for key, message in m['messages'].items():
        where = f'messages.{key}'
        _integer(f'{where}.id', message['id'], 0, UNREGULATED_SUBJECT_MAX)
        _integer(f'{where}.period_ms', message['period_ms'], 1, 60_000)
        _text(f'{where}.type', message['type'], TYPE)
        for end in ('from', 'to'):
            if message[end] not in m['nodes']:
                raise MatrixError(f'{where}.{end}: "{message[end]}" is not a node')
        if message['from'] == message['to']:
            raise MatrixError(f'{where}: from and to are the same node')
        if key in m['subjects']:
            raise MatrixError(f'{where}: the name is already used in subjects')
        if message['id'] in [subject['id'] for subject in m['subjects'].values()]:
            raise MatrixError(f'{where}: id {message["id"]} is already used in subjects')

    _entries('registers', m['registers'], ('name', 'description'), 'name')
    for key, register in m['registers'].items():
        _text(f'registers.{key}.name', register['name'], REGISTER)

    _entries('status_codes', m['status_codes'], ('code', 'description'), 'code')
    for key, status in m['status_codes'].items():
        _integer(f'status_codes.{key}.code', status['code'], 0, STATUS_CODE_MAX)
    if m['status_codes'].get('idle', {}).get('code') != 0:
        raise MatrixError('status_codes.idle: must be 0, the code of a node with nothing to report')


def quanta(m):
    timing = m['bus']['timing']
    return 1 + timing['prop_seg'] + timing['phase_seg1'] + timing['phase_seg2']


def prescaler(m, node):
    return node['can_clock'] // (m['bus']['bitrate'] * quanta(m))


def sample_point(m):
    """In percent of the bit."""
    return 100 * (quanta(m) - m['bus']['timing']['phase_seg2']) / quanta(m)


def tolerance(m):
    """The largest error of each oscillator, in percent: the two conditions of classic CAN."""
    t, n = m['bus']['timing'], quanta(m)
    return 100 * min(min(t['phase_seg1'], t['phase_seg2']) / (2 * (13 * n - t['phase_seg2'])), t['sjw'] / (20 * n))


def message_can_id(m, subject, node):
    """The 29-bit CAN ID of a message: priority, two reserved bits set, subject-ID, source node-ID."""
    return m['bus']['priority'] << 26 | 0b11 << 21 | subject << 8 | node


def load(text):
    try:
        matrix = yaml.load(text, Loader=Loader)
    except yaml.YAMLError as error:
        raise MatrixError(f'not valid YAML: {error}') from error
    validate(matrix)
    return matrix


def header(m):
    major, minor, patch = m['version'].split('.')
    groups = [
        ('Version of the matrix. A consumer compares it with the tag it pins.', [
            ('VERSION_MAJOR', f'{major}U'), ('VERSION_MINOR', f'{minor}U'), ('VERSION_PATCH', f'{patch}U'),
            ('VERSION_STRING', f'"{m["version"]}"')]),
        ('Bus: classic CAN', [('BITRATE', f'{m["bus"]["bitrate"]}UL'), ('PRIORITY', f'{m["bus"]["priority"]}U')]),
        ('Bit timing in time quanta. A register may take the value minus 1.', [
            ('BIT_QUANTA', f'{quanta(m)}U'), *((f'BIT_{k.upper()}', f'{v}U') for k, v in m['bus']['timing'].items())]),
        ('Clock of the CAN controller that the prescaler is for, in Hz', [
            define for k, v in m['nodes'].items() if 'can_clock' in v
            for define in ((f'CLOCK_{k.upper()}', f'{v["can_clock"]}UL'),
                           (f'PRESCALER_{k.upper()}', f'{prescaler(m, v)}U'))]),
        ('Heartbeat', [('HEARTBEAT_PERIOD_MS', f'{m["heartbeat"]["period_ms"]}U'),
                       ('HEARTBEAT_OFFLINE_TIMEOUT_MS', f'{m["heartbeat"]["offline_timeout_ms"]}U')]),
        ('Node IDs', [(f'NODE_{k.upper()}', f'{v["id"]}U') for k, v in m['nodes'].items()]),
        ('Node names, for the node info', [(f'NODE_NAME_{k.upper()}', f'"{v["name"]}"') for k, v in m['nodes'].items()]),
        ('Subject IDs', [(f'SUBJECT_{k.upper()}', f'{v["id"]}U') for k, v in m['subjects'].items()]),
        ('Subject IDs of the messages between the RT-Node and the Linux-Node', [
            (f'SUBJECT_{k.upper()}', f'{v["id"]}U') for k, v in m['messages'].items()]),
        ('Periods of these messages', [
            (f'PERIOD_{k.upper()}_MS', f'{v["period_ms"]}U') for k, v in m['messages'].items()]),
        ('Service IDs', [(f'SERVICE_{k.upper()}', f'{v["id"]}U') for k, v in m['services'].items()]),
        ('Register names', [(f'REGISTER_{k.upper()}', f'"{v["name"]}"') for k, v in m['registers'].items()]),
        ('Status codes in the heartbeat of the bootloader. A code from FIRST_FAILURE on means that the update failed.', [
            *((f'STATUS_{k.upper()}', f'{v["code"]}U') for k, v in m['status_codes'].items()),
            ('STATUS_FIRST_FAILURE', f'{FIRST_FAILURE}U')]),
    ]
    lines = ['/* The NEXUS CAN matrix. Generated from matrix/nexus.yaml in Nexus-CAN-Utils: do not edit. */',
             '#ifndef NEXUS_CAN_MATRIX_H', '#define NEXUS_CAN_MATRIX_H', '']
    for title, defines in groups:
        lines.append(f'/* {title} */')
        lines += [f'#define NEXUS_CAN_{name} {value}' for name, value in defines]
        lines.append('')
    lines.append('#endif /* NEXUS_CAN_MATRIX_H */')
    return '\n'.join(lines) + '\n'


def table(m):
    def rows(title, head, body):
        return [f'## {title}', '', '| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head),
                *('| ' + ' | '.join(row) + ' |' for row in body), '']

    timing = m['bus']['timing']
    alias = {k: v['alias'] for k, v in m['nodes'].items()}
    lines = ['<!-- Generated from matrix/nexus.yaml by generator/generate.py: do not edit. -->', '# CAN matrix', '',
             f'Version {m["version"]}. The source is [`matrix/nexus.yaml`](../matrix/nexus.yaml); '
             'the decision is SW-14 in Nexus-Platform.', '']
    lines += rows('Bus and heartbeat', ('Parameter', 'Value'), [
        ('Protocol', 'Cyphal on classic CAN'),
        ('Bit rate', f'{m["bus"]["bitrate"] / 1000:g} kbit/s'),
        ('Bit', f'{quanta(m)} time quanta: sync 1, propagation {timing["prop_seg"]}, phase 1 {timing["phase_seg1"]}, '
                f'phase 2 {timing["phase_seg2"]}; jump width {timing["sjw"]}'),
        ('Sample point', f'{sample_point(m):g} %'),
        ('Largest oscillator error', f'{tolerance(m):.3f} % at each node'),
        ('Priority of a message', str(m['bus']['priority'])),
        ('Heartbeat period', f'{m["heartbeat"]["period_ms"]} ms'),
        ('Node offline after', f'{m["heartbeat"]["offline_timeout_ms"]} ms without a heartbeat')])
    lines += rows('Nodes', ('Node ID', 'Node', 'Name in the node info', 'CAN clock', 'Prescaler', 'CAN ID of its heartbeat', 'Description'),
                  [(str(v['id']), v['alias'], f'`{v["name"]}`',
                    f'{v["can_clock"] / 1e6:g} MHz' if 'can_clock' in v else '-',
                    str(prescaler(m, v)) if 'can_clock' in v else '-',
                    f'`{message_can_id(m, m["subjects"]["heartbeat"]["id"], v["id"]):08X}`', v['description'])
                   for v in m['nodes'].values()])
    lines += rows('Subjects', ('Subject ID', 'Name', 'Type', 'Description'),
                  [(str(v['id']), f'`{k}`', f'`{v["type"]}`', v['description']) for k, v in m['subjects'].items()])
    lines += rows('Services', ('Service ID', 'Name', 'Type', 'Client, asks', 'Server, answers', 'Description'),
                  [(str(v['id']), f'`{k}`', f'`{v["type"]}`', ', '.join(alias[n] for n in v['client']),
                    ', '.join(alias[n] for n in v['server']), v['description']) for k, v in m['services'].items()])
    lines += rows('Messages between the RT-Node and the Linux-Node',
                  ('Subject ID', 'CAN ID', 'Name', 'Type', 'From', 'To', 'Period', 'Content'),
                  [(str(v['id']), f'`{message_can_id(m, v["id"], m["nodes"][v["from"]]["id"]):08X}`', f'`{k}`',
                    f'`{v["type"]}`', alias[v['from']], alias[v['to']], f'{v["period_ms"]} ms', v['description'])
                   for k, v in m['messages'].items()])
    lines += rows('Registers', ('Register', 'Description'),
                  [(f'`{v["name"]}`', v['description']) for v in m['registers'].values()])
    lines += rows('Status codes of the bootloader, in its heartbeat', ('Code', 'Name', 'Failure', 'Description'),
                  [(str(v['code']), f'`{k}`', 'yes' if v['code'] >= FIRST_FAILURE else '-', v['description'])
                   for k, v in m['status_codes'].items()])
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description='Generate the outputs of the CAN matrix.')
    parser.add_argument('--check', action='store_true', help='fail when docs/can-matrix.md is stale')
    parser.add_argument('--write', action='store_true', help='regenerate docs/can-matrix.md')
    parser.add_argument('--header', type=Path, metavar='PATH', help='write the C header')
    parser.add_argument('--tag', help='fail when the tag is not v<version of the matrix>')
    args = parser.parse_args()
    if not (args.check or args.write or args.header or args.tag):
        parser.error('nothing to do: give --check, --write, --header or --tag')

    try:
        matrix = load(MATRIX.read_text(encoding='utf-8'))
    except MatrixError as error:
        sys.exit(f'FAIL {MATRIX.relative_to(ROOT)}: {error}')
    if args.tag and args.tag != f'v{matrix["version"]}':
        sys.exit(f'FAIL the tag {args.tag} is not v{matrix["version"]}, the version of the matrix')
    if args.write:
        TABLE.write_text(table(matrix), encoding='utf-8')
    if args.check and (not TABLE.exists() or TABLE.read_text(encoding='utf-8') != table(matrix)):
        sys.exit(f'FAIL {TABLE.relative_to(ROOT)} is stale: run generator/generate.py --write')
    if args.header:
        args.header.parent.mkdir(parents=True, exist_ok=True)
        args.header.write_text(header(matrix), encoding='utf-8')
    print(f'ok: CAN matrix {matrix["version"]}')


if __name__ == '__main__':
    main()
