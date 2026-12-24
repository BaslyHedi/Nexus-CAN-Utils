# Nexus-CAN-Utils

The NEXUS CAN matrix (Cyphal identifiers and data types), its code generators, and the Cyphal flashing client that serves an application image to the bootloader (SW-01).

Part of NEXUS. The definition, decisions and phase plan live in
[Nexus-Platform](https://github.com/BaslyHedi/Nexus-Platform); this repository cites decision IDs (`HW-nn`, `SW-nn`) from there and never restates them.

**Status:** the CAN matrix and its generator are written, not released yet. The flashing client has no code yet. Phase 1 of the plan is in `system/phases.md` in Nexus-Platform.

## What it implements

- Software element: the flashing client (Nexus-Physical-02-05). The software requirements derived from its requirements are in [`docs/requirements.md`](docs/requirements.md).
- Interface definition: the CAN matrix, which is not a software element: [`matrix/nexus.yaml`](matrix/nexus.yaml), readable as [`docs/can-matrix.md`](docs/can-matrix.md), with the reasons of the bit timing in [`docs/bus-timing.md`](docs/bus-timing.md). The bus requirement that cites it is Nexus-Physical-04-R006.
- Decisions: SW-14 (the matrix and its generator), SW-15 (the test messages) and SW-16 (the status codes), not implemented on the nodes yet. SW-01 (OpenCyphal) governs the flashing client, not implemented yet.

## Changing the matrix

Edit `matrix/nexus.yaml`, raise its `version`, then (needs PyYAML):

```bash
python3 generator/generate.py --write                             # docs/can-matrix.md
python3 generator/generate.py --header build/nexus_can_matrix.h   # the C header, not committed
python3 -m unittest discover -s generator/tests
```

The tag `v<version>` publishes the header as a release. A consumer pins the tag and compares `NEXUS_CAN_VERSION_MAJOR`,
`_MINOR` and `_PATCH` of the header with it, so that a mismatch fails its build.

## Licence

Apache-2.0 ([`LICENSE`](LICENSE)). Free to use, reuse and adapt as long as you keep the [`NOTICE`](NOTICE) and credit the source.
