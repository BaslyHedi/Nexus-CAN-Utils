# Nexus-Common

What the NEXUS programs share (SW-22): the CAN matrix and its generator, the in-house Cyphal stack (`cyphal/`), the contract between the STM32 bootloader and the application (`stm32/`), and the Cyphal flashing client that serves an application image to the bootloader (SW-01).

Produces tagged releases that every other repository pins. Phase 1 scope is flashing, heartbeat, version and the bus test messages (SW-15); the messages that drive are Phase 2.

## Conventions

- Decisions are made in Nexus-Platform (`decisions/`). Cite their IDs here; do not restate them.
- **No em-dashes anywhere.** Use a spaced hyphen, a colon or a comma.
- Branch before the first edit; one branch per session; merge through a PR on the owner's go.
- The project's goal is learning, not speed. No dates in plans.

## CAN matrix

- `matrix/nexus.yaml` is the only place where a value of the matrix is written (SW-14). Never edit `docs/can-matrix.md` or the header by hand.
- After a change, run `python3 generator/generate.py --write` and `python3 -m unittest discover -s generator/tests`.
- The nodes are the RT-Node, the Linux-Node, the Linux-Flasher and the Tester, defined in `requirements/glossary.md` of Nexus-Platform. This repository gives their node IDs.
- The Cyphal code of the flashing client is written once, for Linux, and runs on the PC now and on the FRDM later, as the node Linux-Flasher: nothing in it may depend on the PC. Its Cyphal part is a library from the start, so that it can move into another Linux program.
- A released version never changes: raise `version` with each change after its tag.

## Shared code

- Only what two programs share belongs here, and nothing here depends on another NEXUS repository.
- One version for the whole repository: `version` in `matrix/nexus.yaml`. What counts as a breaking change is in `README.md`, *Versions*.
- An address, an offset or a record of the STM32 is written once, in `stm32/include/nexus_stm32/` (SW-12). A changed hand-off record needs new reference records in `stm32/reference/`.
- `cyphal/` is header-only C++17 in the freestanding subset (SW-03): no heap, no exceptions, no RTTI. It builds in the bootloader, in Zephyr and on the PC.
- C and C++ comments are `/* */` only, never `//`. Run the tests of `README.md` after a change.

## Requirements

- The requirements on the software elements are in Nexus-Platform (`requirements/components/`). Cite their IDs; do not restate or list them.
- The software requirements derived from them are in [`docs/requirements.md`](docs/requirements.md), as `CAN-SWR-nnn` blocks (SYS-04). The format is owned by `requirements/README.md` in Nexus-Platform, the writing rules by `requirements/rules.md`.
- Each link is written once, in the block: `Derived-from` for the parents, `Allocated-to` for the code. No coverage table. Numbers are never reused.
- The CAN matrix, the Cyphal stack and the STM32 contract are shared parts, not software elements: they have no software requirements here.
- A software requirement changes in the same PR as its code. The owner writes them: propose one, do not add one unasked.
- After changing them, run the checker from a clone of Nexus-Platform and fix each `FAIL`: `python3 tools/check-requirements.py --downstream Nexus-Common=<path to this clone>`.
