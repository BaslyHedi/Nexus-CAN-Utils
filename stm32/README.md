# STM32 contract

What the bootloader and the application on the STM32H533 have to agree on (SW-22). Plain C headers, so that C, C++, the devicetree and the linker scripts read the same values. The CMake target is `nexus_stm32`.

| File | Holds |
|---|---|
| `include/nexus_stm32/memory_map.h` | the flash and SRAM regions, the version slot, the regions of the two records in the backup SRAM (SW-09, SW-10, SW-24) |
| `include/nexus_stm32/image_record.h` | the offsets in the version record (SW-08, SW-17) |
| `include/nexus_stm32/hand_off.h` | the hand-off record (SW-18) |
| `include/nexus_stm32/start_record.h` | the start record: the starts that the application has not confirmed (SW-24) |
| `reference/nexus_stm32_reference/hand_off.h` | two hand-off records byte by byte, for tests only |
| `tools/stamp_image.py` | writes the length and the CRC into an application image |
| `tests/` | the tests of the tool and of the reference records |

**The memory map is written once, in the C header** (SW-12). Two rules follow from the linker reading the same macros as the compiler: the values are plain hexadecimal, with **no C suffix** (`0x00040000`, not `0x00040000u`, which `ld` rejects) and **no `ld` suffix** (not `256K`, which C rejects).

**The reference records** test the two sides of the hand-off against each other, without either having the code of the other: the application checks that it writes these bytes, the bootloader that it reads them.

## Stamp an application

The bootloader starts an image only when its version record holds its length and its CRC (SW-17). The build of an application leaves them erased, and this tool writes them:

```
python3 stm32/tools/stamp_image.py app.bin -o app_stamped.bin
python3 stm32/tools/stamp_image.py --check app_stamped.bin
```

It refuses an image without a version record, linked for another address, or too large. An application flashed by the ST-LINK has to be stamped too.
