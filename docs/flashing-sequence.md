# Flashing sequence

The update as the Cyphal standard defines it, and what NEXUS adds. The requirements are in
[requirements.md](requirements.md); this note gives their source.

Checked against the Cyphal Specification v1.0, revision 2025-05-16, section 5.3.9, and the comments of the data types it
points to: `uavcan.node.ExecuteCommand` 1.3, `uavcan.file.Read` 1.1, `uavcan.file.GetInfo` 0.2, `uavcan.node.Heartbeat` 1.0
and `uavcan.node.GetInfo` 1.0.

```text
flashing client                                   STM32 node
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
      |-- node.GetInfo ------------------------------>|
      |<- software version ---------------------------|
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
| **Nothing reports that the update succeeded.** The last block only says that the file was read | The client waits for the node to leave SOFTWARE_UPDATE, then compares the version in its node info with the image |
| No response time-out | 1 s for the software-update request. To confirm on the bench |
| No time-out for a node that stops reading | 10 s without progress. To confirm on the bench |
| Which files are served | The image of the running download and no other, under its file name. No path can leave a folder, and a Linux file name always fits the 255 bytes of a path |

## Limits

- The node info carries the major and minor version only, while the version record of an image (SW-08) also has the bugfix.
  Two builds that differ in the bugfix alone look the same to the client.
