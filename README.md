# K2 FPGA Manager

K2 FPGA Manager turns the RP2040 on the Wildbits/K2 into an FPGA boot
supervisor. It chooses a core for the physical context selected by the DIP
switches, programs the Artix FPGA, and then stays available to the running K2
through a small supervisor mailbox.

The companion [K2 Core Manager](k2/README.md) application provides the user
interface. From the K2 itself it can browse cores on either SD card, copy them
between cards, install gzip images into replaceable flash, choose the next boot
core, inspect the boot log, and start a core without changing the saved default.

## Hardware revisions

K2 hardware was produced by Wildbits and by Foenix Retro Systems (FRS). The
firmware target is determined by the revision printed on the PCB:

| Hardware | Revision |
| --- | --- |
| Wildbits K2 or FRS purple board | RevB0C |
| Earlier FRS black prototype board | RevB3B |

The Wildbits PCB is also black, so color alone does not distinguish it from an
FRS black board. Use the printed revision when choosing firmware.

## What a context represents

The K2 has four hardware contexts selected by the physical DIP switches. A
context selects both an FPGA core and one 512 KiB slice of the K2's 2 MiB NOR
flash. The core defines the hardware presented by the FPGA; the associated NOR
slice supplies that context's firmware or operating environment. Changing the
context can therefore change the identity of the machine, rather than merely
selecting a different application.

Current examples include the 65816-based K2 2x core and a 6809 core intended
for NitrOS-9. Other platform-specific cores can use the remaining contexts and
their independent NOR slices. Because the DIP switches also select the NOR
slice, the manager can prepare another context but cannot switch the running
machine into it in software. Select the context physically and restart the K2.

## System model

The manager works with four physical FPGA contexts and four kinds of storage:

| Storage | Role |
| --- | --- |
| RP2040 SD card | Core library, organized as `CNTX1/` through `CNTX4/`. |
| K2/MicroKernel SD card | The user's normal filesystem and a convenient source or destination for core files. |
| K2 NOR flash | Four 512 KiB slices selected by the physical context switches. This is separate from the RP2040's flash. |
| RP2040 flash | Four logical gzip slots sharing an 8 MiB pool of 64 KiB blocks, plus firmware and one immutable recovery core shared by contexts 1 and 4. |

Each context has an independent saved boot choice. The available choices are:

- `AUTO`: discover a core on the RP2040 SD card, then try the context's
  replaceable flash slot;
- an exact SD path: try that file, then the replaceable flash slot;
- `FLASH`: try the replaceable slot, then automatic SD discovery; or
- `GOLDEN`: boot the immutable recovery image. This choice exists in contexts
  1 and 4; both use the same embedded payload.

Contexts 1 and 4 add the immutable recovery image after the mutable fallbacks
above. Contexts 2 and 3 have no embedded core. If every mutable source for one
of those contexts fails, move the physical switches to context 1 or 4 and use
the recovery environment to repair the affected SD directory, flash slot, or
saved selection. Context 4 retains this fallback for compatibility with the
original K2 context layout; it does not consume a second copy of the image.

The embedded image is the board-specific K2 2x core shared by contexts 1 and 4:

- `fpga/B0C/context1.gz` for RevB0C hardware
- `fpga/B3B/context1.gz` for RevB3B hardware

The two FPGA bitstreams are not interchangeable and are clearly marked in the
releases as two separate versions.

## Recovery workflow

Context 1 is the normal 2x environment and the recommended recovery path for
the whole machine. Context 4 provides the same recovery image for historical
compatibility.

1. Set the physical context switches to context 1.
2. Restart the computer. If the saved context-1 sources are suspect, keep RESET
   held through the restart to force the embedded recovery core.
3. Run `k2coremgr.pgz`, or use the equivalent two-block `coremgr.kup` build.
4. Use Left/Right to inspect another context. Copy a core from the local K2 SD
   with `F5`, program its flash slot with `F3`, or save a new default with
   `F7`.
5. Set the physical switches to the repaired context and restart the machine.

The manager may maintain another context while a recovery core is running, but
it cannot run that context in place: the DIP switches also select the
corresponding FLASH area for the core to use and must be changed before boot.

## Core files and SD layout

The RP2040 SD card must contain a single FAT16 or FAT32 volume. Missing context
directories are created automatically when the card is writable:

```text
CNTX1/
CNTX2/
CNTX3/
CNTX4/
```

The card is optional. Without it, the supervisor can still boot and update the
replaceable flash slots, and contexts 1 and 4 can still use embedded recovery.

Raw `.bin` and gzip-compressed `.bin.gz`/`.gz` cores are accepted from SD. The
uncompressed FPGA payload must be exactly 9,730,652 bytes. Replaceable flash
accepts gzip only. The four logical slots share 8 MiB; an individual image may
use any free 64 KiB blocks, even when they are not contiguous. A replacement
needs enough free space for the complete new image while its old image remains
allocated. Error `$31` means more free space is needed: explicitly delete an
unneeded flash core and retry.

Automatic SD discovery checks, in order:

1. `CNTXn/contextn.bin`;
2. `Wildbits*.gz`, then `Wildbits*.bin`;
3. any other `.gz`, then any other `.bin`.

Hidden files are ignored. When several files match a step, the one whose name
sorts last alphabetically (ignoring case) is tried, so names like
`Wildbits_2026-12-01.gz` or `core_v3.bin` pick the latest version.

Directories, dotfiles, and FAT hidden/system entries are omitted from the
catalog. Named uploads use hidden temporary and backup files so an interrupted
copy does not replace the previous destination.

## Using the K2 application

`k2coremgr.pgz` and `coremgr.kup` open the RP2040 catalog. `Tab` switches to
the K2's local SD browser. The most important controls are:

| Key | Action |
| --- | --- |
| Up/Down | Move the selection |
| Left/Right | Change context in the catalog, or jump ten entries in the local SD browser |
| Enter | Run the selected core once without changing the default |
| `F3` | Copy the selected gzip core into the displayed context's flash slot |
| `F5` | Copy a local-SD core to RP2040 SD, or copy an SD, flash, or golden catalog image to K2 SD |
| `F7` | Save the selected catalog entry as the default |
| `S` | Save the selected entry as default and run it |
| `F2` | Display the RP2040 boot and fallback log |
| `F8` | Restart the RP2040 and repeat FPGA loading |
| `U` | From the local SD view, install a board-specific `.k2fw` FPGA Manager update |
| Q | Restart the K2 through the FPGA host-reset registers |
| RUN/STOP | Close Help or Diagnostics; cancel image validation |

Catalog markers are an amber triangle for the cursor, a green check for the
saved default, and an orange dot for the core that actually booted. See
[k2/README.md](k2/README.md) for more details.

## Safety and validation

The manager validates gzip structure, uncompressed size, FPGA `INIT_B`
behavior, flash page readback, and persistent metadata. Flash uploads write
unallocated blocks and publish the new block list only after the complete
upload passes its transport checksum and page-readback checks. Interrupted
uploads leave the previous core usable. Incremental SD copies erase one
allocation block per step.

For an explicit `FLASH` selection, confirmed firmware skips the application
payload SHA-256 at startup; manifest and entry-vector checks remain. Pending
updates, trial rollback, and recovery still require full verification. Holding
RESET at loader startup also keeps full verification. SD mounts only when an SD
boot source, fallback, catalog scan, or file operation needs it. Successful flash
and golden boots do not initialize SD.

Gzip programming skips the decompressed payload CRC-32 and unused raw-deflate
Adler-32 calculation. It still checks the gzip header/trailer structure, exact
output size and FPGA completion status. Legacy fixed-slot boots also check
erased padding; allocated cores read only their recorded compressed length. Upload/copy CRC
checks and flash readback verification remain enabled.

Boot timings are reported in microseconds over the console and in Core Manager's
boot log: loader, application entry to configured core, SD initialization when
attempted, and gzip input/inflate/transfer/padding/FPGA initialization/completion.
The inflate timing includes memory-source flash reads and miniz's internal copy;
transfer timing includes the DMA wait. Totals also include other startup work
and logging. These are on-device measurements, not predicted boot times.

The loader fast path and loader timing handoff require installing the full
board-specific UF2 through USB or programming it through SWD. A `.k2fw`
application update cannot replace the loader; firmware 1.17 requires the full
installation first to upgrade to loader ABI 2.

Boot selections remain in their original alternating CRC-protected metadata
sectors. Core labels, lengths, checksums, and block lists have a separate pair
of allocation journal records. Lost or corrupt boot-selection metadata defaults
context 1 to `GOLDEN` and the other contexts to `AUTO`. Context 4's `AUTO` path still ends with the shared
embedded recovery image if its SD and replaceable-flash candidates fail.

The K2 does not route the FPGA `DONE` pin to the RP2040. The manager can prove
that a bitstream has the right shape and that `INIT_B` remained healthy, but it
cannot prove that the loaded core reached a useful application state. A core
that lacks the supervisor mailbox also cannot be managed after it starts.
The embedded recovery core in context 1 or 4 is the independent way back from
either case.

## Flash allocation migration

Firmware 1.17 uses loader ABI 2. Install the full board-specific UF2 once to
upgrade the loader; a `.k2fw` update from an ABI-1 installation is rejected.
Subsequent compatible firmware updates use `.k2fw` as before.

Existing fixed-slot images remain at their old addresses and continue to boot.
The first flash upload or deletion validates all four legacy slots, records
valid gzip lengths/block lists, and releases unused tails. This one-time scan
can take several seconds. Unrecognized nonempty slots are reserved in full and
shown in Core Manager for explicit deletion. Migration does not run during an
unconfirmed trial boot. Firmware partitions and saved boot selections stay put.

Allocation records occupy reserved blocks at `0x7C0000` and `0x7D0000`; a
persistent compatibility guard occupies `0x7F0000`, beyond the end of legacy
flat factory images (whose address gaps may contain zeros). After migration, the new
loader rejects ABI-1 applications, including rollback/staging candidates.
Manually flashing an old factory UF2 replaces that protection: do not downgrade
that way or use old fixed-address FPGA preload images on a migrated device.
Use the sparse factory UF2 for installation; writing a flat factory `.bin`
across its address gaps would overwrite the allocation journal. SWD programming
must likewise preserve sectors outside the ELF/UF2 image ranges.

Each metadata commit retains the prior valid record. Before allocating blocks
again, a checkpoint makes both records describe the current live images, so
blocks referenced by a surviving fallback record cannot be reused prematurely.
If both allocation records are lost after migration, writes and fixed-slot
fallback are disabled; embedded recovery remains available.

## Installing firmware

Release packages contain separate UF2 and ELF files for the two board
revisions. Check the revision of your K2 PCB and use only the matching
file:

| PCB revision | BOOTSEL | SWD |
| --- | --- | --- |
| RevB0C | `fpga_mgr_B0C.uf2` | `fpga_mgr_B0C.elf` |
| RevB3B | `fpga_mgr_B3B.uf2` | `fpga_mgr_B3B.elf` |

The release package's `K2-FPGA-MANAGER.pdf` contains the installation guide,
operating reference, and recovery procedures.
The UF2 and ELF include the same supervisor firmware and matching immutable
recovery core, shared by contexts 1 and 4. They do not overwrite the four
replaceable slots.

These factory images introduce the protected first-stage loader and must be
installed once through BOOTSEL or SWD when migrating from older firmware.
They initialize the separate firmware-update journal but preserve core boot
metadata and all replaceable FPGA slots.
After that migration, normal releases can be installed in-system: copy the
matching `.k2fw` package to the K2 SD card, select it in the Core Manager's
Local SD view, and press `U`. The update does not require the optional RP2040
SD card. See [the firmware-update design](docs/rp2040-firmware-updates.md) for
the flash layout and rollback guarantees.

## Building

Prerequisites are Raspberry Pi Pico SDK 2.3.0 or newer, the ARM embedded GCC
toolchain (including newlib), CMake, a build tool, and Python 3. `picotool`,
`64tass`, [`uv`](https://docs.astral.sh/uv/),
[`just`](https://github.com/casey/just), and `foenixmgr` support the UF2, K2
application, tests, PDF documentation, and release workflows.

Frequently used build commands are listed below. Run `just` without arguments
list all available commands.

### `just build-release`

Builds the release firmware in `build/release/`.

### `just build-uart-debug`

Builds the firmware for development use, in `build/uart-debug/`, with its
console output mirrored to the K2's FTDI UART.

### `just build-custom-golden <board> <image> [label]`

Builds one board's (`B0C` or `B3B`) firmware with a different embedded recovery
image. The build goes in `build/custom-golden/<board>/`. The label defaults to
the image's file name.

### `just build-k2-core-manager`

Builds the K2 Core Manager in `k2/build/`.

### `just package-release`

Creates a release package in `build/release/package/`. Builds the release
firmware and the Core Manager as needed.

### `just test`

Runs the unit tests.

### Build outputs

For each board revision (`B0C` and `B3B`), a build produces the following:

- `fpga_mgr_<board>.uf2` and `.elf`: factory images (loader + application)
  for installing over USB (`.uf2`) or SWD (`.elf`);
- `fpga_mgr_<board>_<version>.k2fw`: the application update package for
  installing with the Core Manager;
- `fpga_mgr_<board>.bin`: the factory image as a flat binary; do not install
  it, as writing it would overwrite the allocation journal;
- `fpga_mgr_app_<board>.elf`: the application without the loader, for debugging
  over SWD; it cannot be installed by itself.
  
See [Installing firmware](#installing-firmware) for which to use when.

> [!NOTE]
> Firmware images with a preloaded FPGA core (`_with_fpga.uf2`) are no longer
> built: with cores sharing one flash pool, writing a core to a fixed address
> could overwrite another one. For faster boots, copy a gzip core into the
> context's flash slot with the Core Manager and save `FLASH` as its boot
> choice. Flash boots skip the SD card entirely.

## Release versioning

The project version in `CMakeLists.txt` (`project(fpga_mgr VERSION x.y ...`)
determines the release version embedded in the UF2 metadata, the mailbox
firmware version, the `.k2fw` package names and metadata, and the release
package's ZIP name.

## Runtime interface

After programming the FPGA, the RP2040 remains available as a PIO-based SPI
mode-0 slave. The FPGA exposes this service to the 65816 at `$DDE0-$DDEF`.
The protocol supports catalog snapshots, persistent selections, boot status
and logs, transactional SD transfers, verified flash programming, deletion,
one-shot reconfiguration, and supervisor restart.

The CPU register map and wire format are maintained in
`docs/rp2040-mailbox.md` in the FPGA cores repository. That specification is
authoritative for command layouts, response pipelining, retry behavior, and
error values; the top-level README deliberately does not duplicate a
version-by-version protocol changelog.

## Repository map

- `fpga_mgr.cpp`, `supervisor_service.cpp`: boot and runtime supervisor logic
- `boot_config.cpp`: persistent selections and replaceable-slot metadata
- `fpga/B0C/`, `fpga/B3B/`: board-specific recovery payloads shared by contexts 1 and 4
- `k2/`: interactive manager and standalone uploader for the 65816
- `release/README.md`: end-user installation and quick-reference guide
- `docs/core-bundles-and-loader.md`: future bundle/loader architecture notes
- `docs/rp2040-firmware-updates.md`: failure-safe in-system firmware update design and implementation

The firmware is distributed under the BSD 3-Clause License. The portions of
the K2 interface adapted from PEXEC retain their MIT notice in
[`k2/PEXEC-NOTICE.md`](k2/PEXEC-NOTICE.md).
