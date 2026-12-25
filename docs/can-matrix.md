<!-- Generated from matrix/nexus.yaml by generator/generate.py: do not edit. -->
# CAN matrix

Version 0.3.0. The source is [`matrix/nexus.yaml`](../matrix/nexus.yaml); the decision is SW-14 in Nexus-Platform.

## Bus and heartbeat

| Parameter | Value |
|---|---|
| Protocol | Cyphal on classic CAN |
| Bit rate | 500 kbit/s |
| Bit | 16 time quanta: sync 1, propagation 6, phase 1 7, phase 2 2; jump width 2 |
| Sample point | 87.5 % |
| Largest oscillator error | 0.485 % at each node |
| Priority of a message | 4 |
| Heartbeat period | 1000 ms |
| Node offline after | 3000 ms without a heartbeat |

## Nodes

| Node ID | Node | Name in the node info | CAN clock | Prescaler | CAN ID of its heartbeat | Description |
|---|---|---|---|---|---|---|
| 10 | RT-Node | `nexus.rt` | 24 MHz | 3 | `107D550A` | Real-time control, the STM32: bootloader, FBL-Updater and application, one at a time |
| 20 | Linux-Node | `nexus.linux` | 40 MHz | 5 | `107D5514` | High-level compute, the FRDM-IMX91S: drives the RT-Node |
| 21 | Linux-Flasher | `nexus.linux-flasher` | 40 MHz | 5 | `107D5515` | The flashing client once it runs on the FRDM-IMX91S, beside the Linux-Node |
| 126 | Tester | `nexus.tester` | - | - | `107D557E` | PC on the diagnostic port: flashing client or diagnostic tool, one at a time |

## Subjects

| Subject ID | Name | Type | Description |
|---|---|---|---|
| 7509 | `heartbeat` | `uavcan.node.Heartbeat.1.0` | Presence, health and mode of a node |

## Services

| Service ID | Name | Type | Client, asks | Server, answers | Description |
|---|---|---|---|---|---|
| 384 | `register_access` | `uavcan.register.Access.1.0` | Tester, Linux-Flasher | RT-Node | Read a version register |
| 385 | `register_list` | `uavcan.register.List.1.0` | Tester | RT-Node | List the registers of a node |
| 405 | `file_get_info` | `uavcan.file.GetInfo.0.2` | RT-Node | Tester, Linux-Flasher | Size of the image |
| 408 | `file_read` | `uavcan.file.Read.1.1` | RT-Node | Tester, Linux-Flasher | One block of the image |
| 430 | `node_get_info` | `uavcan.node.GetInfo.1.0` | Tester | RT-Node, Linux-Node, Linux-Flasher, Tester | Name and version of a node |
| 435 | `execute_command` | `uavcan.node.ExecuteCommand.1.3` | Tester, Linux-Flasher | RT-Node | Software-update request |

## Messages between the RT-Node and the Linux-Node

| Subject ID | CAN ID | Name | Type | From | To | Period | Content |
|---|---|---|---|---|---|---|---|
| 1000 | `1063E814` | `test_readiness_command` | `reg.udral.service.common.Readiness.0.1` | Linux-Node | RT-Node | 1000 ms | State asked of the RT-Node: sleep, standby or engaged |
| 1001 | `1063E914` | `test_speed_request` | `uavcan.si.unit.velocity.Scalar.1.0` | Linux-Node | RT-Node | 100 ms | Vehicle speed in m/s |
| 1002 | `1063EA14` | `test_steering_request` | `uavcan.si.unit.angle.Scalar.1.0` | Linux-Node | RT-Node | 100 ms | Steering angle in rad |
| 1100 | `10644C0A` | `test_state` | `reg.udral.service.common.Heartbeat.0.1` | RT-Node | Linux-Node | 1000 ms | The readiness last received, and the health of the RT-Node |
| 1101 | `10644D0A` | `test_speed_echo` | `uavcan.si.unit.velocity.Scalar.1.0` | RT-Node | Linux-Node | 100 ms | The speed last received, in m/s |
| 1102 | `10644E0A` | `test_steering_echo` | `uavcan.si.unit.angle.Scalar.1.0` | RT-Node | Linux-Node | 100 ms | The steering angle last received, in rad |

## Registers

| Register | Description |
|---|---|
| `nexus.version.bootloader` | Version string of the bootloader |
| `nexus.version.application` | Version string of the application |

## Status codes of the bootloader, in its heartbeat

| Code | Name | Failure | Description |
|---|---|---|---|
| 0 | `idle` | - | Nothing to report |
| 1 | `erasing` | - | Erasing the application region |
| 2 | `receiving` | - | Receiving and programming the image |
| 3 | `checking` | - | Checking the CRC of the programmed image |
| 16 | `crc_error` | yes | The CRC of the programmed image is wrong |
| 17 | `image_too_large` | yes | The image does not fit the application region, nothing was erased |
| 18 | `transfer_timeout` | yes | The file server stopped answering |
| 19 | `flash_error` | yes | An erase or a write of the flash failed |
| 20 | `file_error` | yes | The file server answered with an error or an empty file |
| 21 | `size_mismatch` | yes | The length received is not the size announced |
| 22 | `start_failed` | yes | The application did not confirm its last starts, the bootloader stays (SW-24) |
