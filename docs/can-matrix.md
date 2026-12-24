<!-- Generated from matrix/nexus.yaml by generator/generate.py: do not edit. -->
# CAN matrix

Version 0.1.0. The source is [`matrix/nexus.yaml`](../matrix/nexus.yaml); the decision is SW-14 in Nexus-Platform.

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

| Node ID | Node | CAN clock | Prescaler | CAN ID of its heartbeat | Description |
|---|---|---|---|---|---|
| 10 | RT-Node | 24 MHz | 3 | `107D550A` | Real-time control, the STM32: bootloader, FBL-Updater and application, one at a time |
| 20 | Linux-Node | 40 MHz | 5 | `107D5514` | High-level compute, the FRDM-IMX91S: drives the RT-Node, and flashes it later |
| 126 | Tester | - | - | `107D557E` | PC on the diagnostic port: flashing client or diagnostic tool, one at a time |

## Subjects

| Subject ID | Name | Type | Description |
|---|---|---|---|
| 7509 | `heartbeat` | `uavcan.node.Heartbeat.1.0` | Presence, health and mode of a node |

## Services

| Service ID | Name | Type | Description |
|---|---|---|---|
| 384 | `register_access` | `uavcan.register.Access.1.0` | Read a version register |
| 385 | `register_list` | `uavcan.register.List.1.0` | List the registers of a node |
| 405 | `file_get_info` | `uavcan.file.GetInfo.0.2` | Size of the image, asked by the RT-Node |
| 408 | `file_read` | `uavcan.file.Read.1.1` | One block of the image, asked by the RT-Node |
| 430 | `node_get_info` | `uavcan.node.GetInfo.1.0` | Name and version of a node |
| 435 | `execute_command` | `uavcan.node.ExecuteCommand.1.3` | Software-update request |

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
