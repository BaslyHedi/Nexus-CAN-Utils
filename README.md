# Nexus-Common

What the NEXUS programs share (SW-22): the CAN matrix and its generator, the in-house Cyphal stack, the contract between the STM32 bootloader and the application, and the Cyphal flashing client that serves an application image to the bootloader (SW-01). It was called Nexus-CAN-Utils up to v0.1.0.

Part of NEXUS. The definition, decisions and phase plan live in
[Nexus-Platform](https://github.com/BaslyHedi/Nexus-Platform); this repository cites decision IDs (`HW-nn`, `SW-nn`) from there and never restates them.

**Status:** the matrix, the Cyphal stack and the STM32 contract are used by the bootloader and the application. The flashing client has no code yet. Phase 1 of the plan is in `system/phases.md` in Nexus-Platform.

## Layout

| Folder | Owns | Used by |
|---|---|---|
| `matrix/`, `generator/` | the CAN matrix, and the generator of its C header and its table | every program on the bus |
| [`cyphal/`](cyphal/README.md) | the in-house Cyphal stack, header-only C++17 | the bootloader, the application |
| [`stm32/`](stm32/README.md) | the memory map, the version record, the hand-off record, the start record, the image tool | the bootloader, the application |
| `tests/` | the CMake project of the C and C++ tests | - |
| `third_party/` | doctest, for the tests only | - |
| `docs/` | the table of the matrix, the bit timing, the flashing sequence, the software requirements | - |

Only what two programs share belongs here. Nothing here depends on another NEXUS repository.

## Versions

**One version covers the whole repository**, the `version` of `matrix/nexus.yaml`, and the tag is `v<version>`. A consumer pins
a tag. A change that a consumer has to follow, such as an identifier of the matrix, an address of the memory map, a field of a
record or a signature of the stack, raises the minor version while the major one is 0, and the major version after that. **The
bootloader and the application then move to the new tag together**: no build sees that the two pin different layouts.

## What it implements

- Software element: the flashing client (Nexus-Physical-02-05). The software requirements derived from its requirements are in [`docs/requirements.md`](docs/requirements.md).
- Interface definition: the CAN matrix, which is not a software element: [`matrix/nexus.yaml`](matrix/nexus.yaml), readable as [`docs/can-matrix.md`](docs/can-matrix.md), with the reasons of the bit timing in [`docs/bus-timing.md`](docs/bus-timing.md). The bus requirement that cites it is Nexus-Physical-04-R006.
- Decisions: SW-02 (the Cyphal stack), SW-12 (the memory map in one C header), SW-14 (the matrix and its generator), SW-15 (the test messages), SW-16 (the status codes), SW-17 (the length and the CRC of an image), SW-18 (the hand-off record), SW-22 (this repository) and SW-24 (the start record and its status code). SW-01 (OpenCyphal) governs the flashing client, not implemented yet.

## Changing the matrix

Edit `matrix/nexus.yaml`, raise its `version`, then (needs PyYAML):

```bash
python3 generator/generate.py --write                             # docs/can-matrix.md
python3 generator/generate.py --header build/nexus_can_matrix.h   # the C header, not committed
python3 -m unittest discover -s generator/tests
```

## Tests

```bash
git submodule update --init
cmake -S tests -B build -G Ninja && cmake --build build
ctest --test-dir build --output-on-failure
```

## Releases

The tag `v<version>` publishes the header as a release. A consumer pins the tag and compares `NEXUS_CAN_VERSION_MAJOR`,
`_MINOR` and `_PATCH` of the header with it, so that a mismatch fails its build.

## Licence

Apache-2.0 ([`LICENSE`](LICENSE)). Free to use, reuse and adapt as long as you keep the [`NOTICE`](NOTICE) and credit the source.
