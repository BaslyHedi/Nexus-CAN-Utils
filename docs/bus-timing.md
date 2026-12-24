# Bit timing

Why the bit in [`matrix/nexus.yaml`](../matrix/nexus.yaml) looks the way it does. The values are in [can-matrix.md](can-matrix.md).

## The controllers and their pins

| Node | Controller | Transmit | Receive | Transceiver |
|---|---|---|---|---|
| RT-Node | FDCAN2 | PB13 | PB12 | SN65HVD230 module (HW-22) |
| Linux-Node, Linux-Flasher | CAN1, `flexcan1` in the device tree | GPIO_IO28 | GPIO_IO29 | TJA1051T/3 on the board (U11), CAN_H and CAN_L on J7 pins 8 and 10 |

The standby pin of the TJA1051T/3 is on GPIO1_IO10 (pad `PDM_BIT_STREAM1`); Linux drives it through the regulator `can-stby`. CAN2
of the i.MX 91 is not wired to the transceiver and not enabled, so CAN1 should be `can0`. Sources: the netlist of the FRDM-IMX91S
schematic SCH-95020 rev B, and `imx91-11x11-frdm-s.dts` of the NXP kernel.

## The clocks

| Node | CAN clock | Prescaler for a quantum of 125 ns | Oscillator | Source |
|---|---|---|---|---|
| RT-Node | 24 MHz, `hse_ck`, the reset default of `FDCANSEL` | 3 | crystal, 20 ppm | RM0481 Rev 5 (`RCC_CCIPR5`), UM3121 section 10.2 |
| Linux-Node | 40 MHz, set by the device tree of the NXP kernel | 5 | crystal, 10 ppm | `imx91_93_common.dtsi`, FRDM-IMX91S board BOM (Y3) |
| Tester | Set by the firmware of the adapter | chosen by Linux | not known | Read with `ip -details link show can0` |

500 kbit/s is a bit of 2 µs. With **16 quanta of 125 ns** both controllers divide their clock by a whole number, so both have
exactly the same bit and no bit rate error.

## The segments

- **Sample point 87.5 %**, after 14 of 16 quanta. It is what CiA recommends up to 500 kbit/s, and the default of Linux, so the
  Tester samples at the same place without being told.
- **Propagation segment 6 quanta, 750 ns.** The signal has to go to the far node and back within it. With the 255 ns that
  ISO 11898-2 allows for a transceiver loop and about 2.5 m of cable to the Tester at 5 ns/m, that is 2 x (255 + 12.5) = 535 ns.
- **Phase segment 2 and jump width 2 quanta**, the largest jump that a sample point at 87.5 % leaves.

## The oscillators

The two conditions of classic CAN, with the bit in quanta:

- 10 bits between two edges: jump width / (20 x 16) = 0.625 %
- an error frame, 13 bits: phase segment 2 / (2 x (13 x 16 - 2)) = **0.485 %**, the stricter one

The crystals are far inside it. **The internal oscillator (HSI) of the STM32H533 is not**: 0.5 % at 30 °C and a further 1 % over
temperature (data sheet, table 44). The RT-Node must run its CAN from the 24 MHz crystal.

## Setting it on Linux

```bash
sudo ip link set can0 type can tq 125 prop-seg 6 phase-seg1 7 phase-seg2 2 sjw 2
sudo ip link set can0 up
ip -details link show can0      # shows the bit rate, the sample point and the clock
```

With `bitrate 500000` alone, Linux finds the same bit rate and sample point, but chooses the quanta and the jump width itself.

## To confirm on the bench

- That the adapter of the Tester accepts a quantum of 125 ns.
- That `ip -details link show can0` shows a clock of 40 MHz on the Linux-Node, and that `readlink -f /sys/class/net/can0/device`
  contains `443a0000`, the address of CAN1.
- Ten minutes of traffic without an error frame (T2.3).
