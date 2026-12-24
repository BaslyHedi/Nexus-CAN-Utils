<!-- Generated from matrix/nexus.yaml by generator/generate.py: do not edit. -->
# CAN matrix

Version 0.1.0. The source is [`matrix/nexus.yaml`](../matrix/nexus.yaml); the decision is SW-14 in Nexus-Platform.

## Bus and heartbeat

| Parameter | Value |
|---|---|
| Protocol | Cyphal on classic CAN |
| Bit rate | 500 kbit/s |
| Heartbeat period | 1000 ms |
| Node offline after | 3000 ms without a heartbeat |

## Nodes

| Node ID | Name | Description |
|---|---|---|
| 10 | `stm32` | STM32 node: bootloader, FBL-Updater and application, one at a time |
| 20 | `frdm` | FRDM-IMX91S: the heartbeat program |
| 126 | `flashing_client` | Flashing client |
| 127 | `bench_tool` | yakut on the bench PC |

## Subjects

| Subject ID | Name | Type | Description |
|---|---|---|---|
| 7509 | `heartbeat` | `uavcan.node.Heartbeat.1.0` | Presence, health and mode of a node |

## Services

| Service ID | Name | Type | Description |
|---|---|---|---|
| 384 | `register_access` | `uavcan.register.Access.1.0` | Read a version register |
| 385 | `register_list` | `uavcan.register.List.1.0` | List the registers of a node |
| 405 | `file_get_info` | `uavcan.file.GetInfo.0.2` | Size of the image, asked by the STM32 |
| 408 | `file_read` | `uavcan.file.Read.1.1` | One block of the image, asked by the STM32 |
| 430 | `node_get_info` | `uavcan.node.GetInfo.1.0` | Name and version of a node |
| 435 | `execute_command` | `uavcan.node.ExecuteCommand.1.3` | Software-update request |

## Registers

| Register | Description |
|---|---|
| `nexus.version.bootloader` | Version string of the bootloader |
| `nexus.version.application` | Version string of the application |
