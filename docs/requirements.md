# Software requirements

This repository implements one software element of Nexus-Platform: the flashing client (Nexus-Physical-02-05).
The requirements on it are in Nexus-Platform and are not restated or listed here. This file holds the
software requirements derived from them (SYS-04), one block each, named `CAN-SWR-nnn`.

- **Format:** [Software requirements, in their repository](https://github.com/BaslyHedi/Nexus-Platform/blob/main/requirements/README.md#software-requirements-in-their-repository).
- **Writing rules:** [rules.md](https://github.com/BaslyHedi/Nexus-Platform/blob/main/requirements/rules.md), sections 1 and 6.
- **Links:** each is written once, in the block: `Derived-from` for the parents, `Allocated-to` for the code.
- **Check, and what is still to derive**, from a clone of Nexus-Platform:

  ```bash
  python3 tools/check-requirements.py --downstream Nexus-Common=<path to this clone>
  ```

The owner writes them as the design is made.

**The CAN matrix and its generators, the Cyphal stack and the STM32 contract have none here.** They are shared parts, not
software elements, so no element requirement exists to derive from. The programs that use them derive their own.

## Decisions implemented

None yet, the flashing client has no code. SW-01 (OpenCyphal) governs the flashing client and the flashing identifiers; SW-08 and SW-11
(version record) give the version of an image, and SW-13 the registers that report it.

## Software requirements

They cover the flashing sequence, from the Cyphal standard: [flashing-sequence.md](flashing-sequence.md) gives the source of each.
`Allocated-to` stays `-` until the design exists, and `tests` in `Verification` is the host test folder, not created yet.

### CAN-SWR-001

**Statement.** When a download is started on the console, the flashing client shall send the command COMMAND_BEGIN_SOFTWARE_UPDATE of uavcan.node.ExecuteCommand 1.3 to the node that the operator names.

- Derived-from: Nexus-Physical-02-05-R005
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test T1.1
- Decisions: SW-01

### CAN-SWR-002

**Statement.** The flashing client shall set the parameter of the software-update request to the file name of the image.

- Derived-from: Nexus-Physical-02-05-R005
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test T1.1
- Decisions: SW-01

### CAN-SWR-003

**Statement.** If the node answers the software-update request with a status other than STATUS_SUCCESS, then the flashing client shall end the download as failed with the status received.

- Derived-from: Nexus-Physical-02-05-R003, Nexus-Physical-02-05-R005
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test tests

### CAN-SWR-004

**Statement.** If the node leaves the software-update request unanswered for 1 s, then the flashing client shall end the download as failed with the reason no answer.

- Derived-from: Nexus-Physical-02-05-R003, Nexus-Physical-02-05-R005
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test tests

### CAN-SWR-005

**Statement.** When a uavcan.file.Read 1.1 request for the image arrives, the flashing client shall answer with the 256 bytes of the image that start at the requested offset.

- Derived-from: Nexus-Physical-02-05-R001
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test tests, T1.1

### CAN-SWR-006

**Statement.** When a uavcan.file.Read 1.1 request reaches past the end of the image, the flashing client shall answer with only the bytes between the requested offset and the end of the image.

- Derived-from: Nexus-Physical-02-05-R001
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test tests, T1.1

### CAN-SWR-007

**Statement.** When a uavcan.file.GetInfo 0.2 request for the image arrives, the flashing client shall answer with the size of the image in bytes and the flags of a readable file.

- Derived-from: Nexus-Physical-02-05-R001
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test tests, T1.1

### CAN-SWR-008

**Statement.** If a file request names a path other than the image of the running download, then the flashing client shall answer with the error NOT_FOUND.

- Derived-from: Nexus-Physical-02-05-R001
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test tests

### CAN-SWR-009

**Statement.** While a download runs, the flashing client shall serve the content that the image had at the start of the download.

- Derived-from: Nexus-Physical-02-05-R001
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test tests

### CAN-SWR-010

**Statement.** While running, the flashing client shall publish uavcan.node.Heartbeat 1.0 at the rate set in the CAN matrix.

- Derived-from: Nexus-Physical-02-05-R001
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test T1.1

### CAN-SWR-011

**Statement.** The flashing client shall use the node ID that the operator gives on the console.

- Derived-from: Nexus-Physical-02-05-R001, Nexus-Physical-02-05-R005
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test T1.1

### CAN-SWR-012

**Statement.** When a download starts, the flashing client shall read the version string of the image from the version record of the image.

- Derived-from: Nexus-Physical-02-05-R003
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test tests
- Decisions: SW-08, SW-11

### CAN-SWR-013

**Statement.** When the heartbeat of the node leaves the mode SOFTWARE_UPDATE after the end of the image is served, the flashing client shall read the register nexus.version.application of the node.

- Derived-from: Nexus-Physical-02-05-R003
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test T1.1
- Decisions: SW-13

### CAN-SWR-014

**Statement.** When the application version register holds the version string of the image, the flashing client shall log the download as successful.

- Derived-from: Nexus-Physical-02-05-R003
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test tests, T1.1
- Decisions: SW-13

### CAN-SWR-015

**Statement.** If the application version register holds a string other than the version string of the image, then the flashing client shall log the download as failed with the string received.

- Derived-from: Nexus-Physical-02-05-R003
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test tests
- Decisions: SW-13

### CAN-SWR-016

**Statement.** If a download passes 10 s without a file request from the node or a change of the heartbeat mode, then the flashing client shall end the download as failed with the reason time-out.

- Derived-from: Nexus-Physical-02-05-R003
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test tests, T1.1

### CAN-SWR-017

**Statement.** If the image holds no version record, then the flashing client shall reject the download before the software-update request.

- Derived-from: Nexus-Physical-02-05-R003
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test tests
- Decisions: SW-08, SW-11

### CAN-SWR-018

**Statement.** When the heartbeat of the node holds a failure status code of the CAN matrix after the answer STATUS_SUCCESS, the flashing client shall end the download as failed with the name of the status code.

- Derived-from: Nexus-Physical-02-05-R003
- Allocated-to: -
- Design: docs/flashing-sequence.md
- Verification: Test tests, T1.1
- Decisions: SW-16

### CAN-SWR-019

**Statement.** When asked for the node info, the flashing client shall report the node name that the CAN matrix gives to the node ID in use.

- Derived-from: Nexus-Physical-02-05-R006
- Allocated-to: -
- Design: docs/can-matrix.md
- Verification: Test tests, T1.1
- Decisions: SW-14
