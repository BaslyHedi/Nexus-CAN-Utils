# Nexus-CAN-Utils

The NEXUS CAN matrix (Cyphal identifiers and data types), its code generators, and the Cyphal flashing client that serves an application image to the bootloader (SW-01).

Part of NEXUS. The definition, decisions and phase plan live in
[Nexus-Platform](https://github.com/BaslyHedi/Nexus-Platform); this repository cites decision IDs (`HW-nn`, `SW-nn`) from there and never restates them.

**Status:** no code and no matrix yet. Phase 1 of the plan is in `system/phases.md` in Nexus-Platform.

## What it implements

- Software element: the flashing client (Nexus-Physical-02-05). The software requirements derived from its requirements are in [`docs/requirements.md`](docs/requirements.md).
- Interface definition: the CAN matrix, which is not a software element. The bus requirement that cites it is Nexus-Physical-04-R006.
- Decisions: SW-01 (OpenCyphal), not implemented yet.

## Licence

Apache-2.0 ([`LICENSE`](LICENSE)). Free to use, reuse and adapt as long as you keep the [`NOTICE`](NOTICE) and credit the source.
