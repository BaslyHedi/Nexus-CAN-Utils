# Software requirements

This repository implements one software element of Nexus-Platform: the flashing client (Nexus-Physical-02-05).
The requirements on it are in Nexus-Platform and are not restated or listed here. This file holds the
software requirements derived from them (SYS-04), one block each, named `CAN-SWR-nnn`.

- **Format:** [Software requirements, in their repository](https://github.com/BaslyHedi/Nexus-Platform/blob/main/requirements/README.md#software-requirements-in-their-repository).
- **Writing rules:** [rules.md](https://github.com/BaslyHedi/Nexus-Platform/blob/main/requirements/rules.md), sections 1 and 6.
- **Links:** each is written once, in the block: `Derived-from` for the parents, `Allocated-to` for the code.
- **Check, and what is still to derive**, from a clone of Nexus-Platform:

  ```bash
  python3 tools/check-requirements.py --downstream Nexus-CAN-Utils=<path to this clone>
  ```

The owner writes them as the design is made.

**The CAN matrix and its generators have none here.** The matrix is an interface definition, not a software element,
so no element requirement exists to derive from.

## Software requirements

None yet.

## Decisions implemented

None yet. SW-01 (OpenCyphal) governs the flashing client and the flashing identifiers.
