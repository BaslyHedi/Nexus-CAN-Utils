# Flashing sequence

The update as the Cyphal standard defines it, and what NEXUS adds. The requirements are in
[requirements.md](requirements.md); this note gives their source.

Checked against the Cyphal Specification v1.0, revision 2025-05-16, section 5.3.9, and the comments of the data types it
points to: `uavcan.node.ExecuteCommand` 1.3, `uavcan.file.Read` 1.1, `uavcan.file.GetInfo` 0.2, `uavcan.node.Heartbeat` 1.0
and `uavcan.register.Access` 1.0.

```text
flashing client                                   RT-Node
      |                                               |
      |-- ExecuteCommand 65533, "app.bin" ----------->|  application or bootloader
      |<- status SUCCESS -----------------------------|
      |                                               |  application: hand over (SW-10), reset
      |<- Heartbeat, mode SOFTWARE_UPDATE ------------|  bootloader, until the application starts
      |<- file.GetInfo "app.bin" ---------------------|
      |-- size -------------------------------------->|  erase
      |<- file.Read "app.bin", offset 0 --------------|
      |-- 256 bytes --------------------------------->|  program
      |            ... offset + 256 each time ...     |
      |<- file.Read "app.bin", last offset -----------|
      |-- fewer than 256 bytes: end of file --------->|  check the CRC, start the application
      |<- Heartbeat, another mode --------------------|  application
      |-- register.Access nexus.version.application ->|
      |<- version string -----------------------------|
      |   log the result                              |
```

## What the standard fixes

| Point | Source |
|---|---|
| The host is the client of ExecuteCommand; the roles then swap and the host is the file server | ExecuteCommand |
| The parameter of the command is the path the node then reads | ExecuteCommand |
| A status other than SUCCESS means the update does not start | ExecuteCommand |
| A block shorter than 256 bytes, possibly empty, is the end of the file. An image of an exact multiple of 256 bytes ends with an empty block | file.Read |
| A file server supports Read and GetInfo (advised) | Section 5.3.7 |
| The file can change between two reads, and the standard does not prevent it | file.Read |
| Each node with a node ID publishes a heartbeat, at least every 1 s; a node silent for 3 s is offline | Heartbeat |
| The bootloader reports the mode SOFTWARE_UPDATE as long as it runs, also after a failed update (advised) | ExecuteCommand |
| Node IDs 126 and 127 are reserved for diagnostic tools | Section 5.2.1 |

## What the standard leaves open, and the choice here

| Point | Choice |
|---|---|
| **Nothing reports that the update succeeded.** The last block only says that the file was read | The client waits for the node to leave SOFTWARE_UPDATE, then compares its application version register (SW-13) with the version record of the image |
| Node IDs | Fixed in the [CAN matrix](can-matrix.md) (SW-14). The operator gives the client its ID from there |
| **Nothing says why an update failed.** The mode stays SOFTWARE_UPDATE | The bootloader gives the state and the reason in the vendor-specific status code of its heartbeat (SW-16), with the codes of the [CAN matrix](can-matrix.md) |
| No response time-out | 1 s for the software-update request. To confirm on the bench |
| No time-out for a node that stops reading | 10 s without progress. To confirm on the bench |
| Which files are served | The image of the running download and no other, under its file name. No path can leave a folder, and a Linux file name always fits the 255 bytes of a path |

## Limits

- The client needs a version record in the image (SW-08). An image without one is rejected before the request.
- Two builds with the same version string look the same to the client.
- The client logs the success as soon as the version matches. An application that crashes after that shows later, as the status
  code `start_failed` in the heartbeat of the bootloader (SW-24).
