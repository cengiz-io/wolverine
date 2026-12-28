# Reverse-engineering notes for the released Wolverine binaries

This directory records the binary archaeology used to recover behavior from
the last released Wolverine binaries. The accompanying source changes in
`w/wqwk.pas` are a partial, validated source recovery from the 2.32
executable; it is not yet a complete reconstruction of every source delta
between the 2.13 snapshot and the 2.32 release.

## Recovered source changes

The recovered code lives in `w/wqwk.pas` and has been compiled with Borland
Pascal 7.01:

- **QWKE packet loading.** `TQWKPacket.Load` now reads an optional
  `TOREADER.EXT` using the same `IniReadln` / `Pos` / `Upper` / `Strip`
  behavior as 2.32. It implements `ALIAS`, `AREA`, and `BULL`; mapping of
  the area flags is to the existing `AreaType`, `UserStat`, and `Flags`
  fields. The new helper, local layout, and generated instruction shapes
  match the 2.32 binary under the release compiler switches.
- **Offline configuration output.** `TREPPacket.OLC` writes the `AREA`
  settings using the same file and mapping as 2.32. The shipped binary opens
  `TOREADER.EXT` for output—even though it emits the QWKE `D` (drop) flag and
  a `TODOOR.TXT` literal exists unused. That apparent bug is preserved for
  fidelity rather than silently corrected.
- **QWK area-assignment bugfix.** The 2.30 nested area helper passes its
  `FirstThat` callback the wrong static frame, so message area matching reads
  stale stack and normally falls back to the first area. 2.32 replaces this
  with an explicit `At(i)` scan that calls `MesajAlanIliskisi` with Load's
  own frame. The recovered helper restores correct per-area assignment,
  including 2.32's extra `inc(Total)` (a runtime A/B test confirms matched
  areas are counted twice; this is also preserved).
- **Residual WQWK behavior.** The remaining pre-2.30 differences in this unit
  are recovered: `PacketId` comes from field 2 of the CONTROL.DAT line, the
  QWK conversion debug noise is gone, `wmfPersonal` is applied to personal
  messages, the message-init error text and XTI recovery path match the
  later binary, and `UpdateMsgFlags` closes a failed-open stream before
  recreating it. With the release switches, all mapped WQWK functions match
  the 2.32 instruction shapes and the unit has the authentic code length.
  One 4-byte difference remains in `TQWKPacket.Load`'s stack frame: the
  recovered source has `0x5AE` vs the binary's `0x5B2`, so a few local
  offsets differ by four bytes. A non-semantic `spare:longint` placeholder
  reproduces every offset but is not evidence of an original identifier.
- **QText output fixes.** `qScrollUp` uses `rep movsw` without the 386
  `66h` prefix or halving `cx`; `qWrite` sets the BIOS cursor
  unconditionally instead of checking the old `cursor` flag. The rebuilt
  unit matches all 136 2.32 instructions and has the exact unit length.
- **Archive-temp handling.** `WArch.PackArchive` gains the trailing
  `aNew:boolean` parameter. When true it renames the old archive to
  `<dir>arch.tmp` before packing and deletes it afterwards. `PackReplies`
  passes `true`; `NormalClosePacket` passes `false` and no longer saves and
  restores the archive timestamp itself.

Validation used synthetic multi-area QWK and QWKE packets. A rebuilt 2.13
candidate with the QWKE patch produces the same load/debug sequence as
authentic 2.32 except for one old `loading messages` debug line, and the
runtime A/B test shows the area-fix candidate maps messages to areas
1/2/23/2 instead of the broken 1/1/1/1. The overall rebuilt executable is not
byte-identical to 2.32 because older source and non-QWK deltas are still not
fully recovered.

A separate FatalVision-side difference was exposed by a missing `BULL` file:
2.13's `XIO.XGetFileDate` raises an I/O error, while authentic 2.32 continues
as though the date read failed harmlessly. 2.32's compiled routine has no
`@_IOTest` calls there; wrapping the read in `{$I-} ... {$I+}` reproduces the
behavior. That fix belongs in the separate FatalVision repository, not in
Wolverine's `w/wqwk.pas`.

## The gap between source and binaries

The source tree in this repository builds as Wolverine **2.13**:

```pascal
nVersion   = 2; {major version}
rVersion   : string[11] = char(byte('0')+nVersion)+'.13';
```

The public releases are newer, and their notes say that the later source was
lost:

- [2.30](https://github.com/ssg/wolverine/releases/tag/2.30) was the
  authentic trial package recovered from Simtel.
- [2.32](https://github.com/ssg/wolverine/releases/tag/2.32) is the last
  public demo package. Its notes say the source for that version is lost and
  is not completely in sync with the published source.

The 2.32 package's other files are also valuable evidence: `WHATS.NEW`,
`README.TXT`, `FILE_ID.DIZ`, the `.LAN` texts, menu/config files, and the data
files are all original 1990s artifacts.

## Search for a distinct 2.31 package

No public 2.31 binary has been located so far. The following places were
checked:

- The GitHub releases list has assets for 1.04, 1.05, 2.04, 2.30, and 2.32,
  but no 2.31. The 2.32 archive merely carries a leftover 2.31 `FILE_ID.DIZ`.
- The Simtel MS-DOS CD snapshots available on
  [cd.textfiles.com](http://cd.textfiles.com/simtel/) still index only
  `w230.zip` (337,763 bytes, dated 970228, "Wolverine v2.30: BW/QWK
  compatible OLR"). This includes the September 1997, March 1998, and
  January 2001 snapshots.
- [DiscMaster](https://discmaster.textfiles.com/search) searches for
  `w231*`, `wolv231*`, `wolverine231*`, `wv231*`, and `w231e*`/`w231u*`
  variants returned no Wolverine archive. Content searches for
  `"Wolverine v2.31"`, `"Wolverine v2.30 to v2.31 update"`, and
  `"QWKE support added besides"` returned no matches.
- Internet Archive metadata searches and Wayback Machine URL captures for
  `sourtimes.org` and the old `anadolu.edu.tr/~mkapanog` page did not expose
  a 2.31 download.

This is negative evidence, not proof that 2.31 never existed publicly. The
2.32 README describes 2.31 as an intermediate update and still refers to a
"v2.30 to v2.31 upgrade", which is consistent with a registered-user update
whose files were not kept on the public shareware CDs. A private BBS upload,
registered-user disk, or the author's own backup is now the most likely
source for a real 2.31 executable.

## Authentic 2.32 artifacts

The inputs below come from the release asset
[`w232-hitnet-dosbox.zip`](https://github.com/ssg/wolverine/releases/download/2.32/w232-hitnet-dosbox.zip).

| Artifact | Size | SHA-256 |
| --- | ---: | --- |
| release ZIP | 2,961,398 | `c68407c912290dad081b1b6ed5f8bed94ed33953326ff35d0eff668b5a1e7a6c` |
| `drive/W/W.EXE` | 351,248 | `9c0ca2a6ea90bf83e0166a9ccfdd25342638e8370384ea98f7fbd12d80a127d0` |
| `drive/W/W.286` | 34,677 | `7eacc31579779a59c5a3c3a587cfa7b7b69638c2142d4b085085ea6f88641e52` |
| `drive/W/W.OVL` | 65,376 | `d6dddcdbcc7a14f6dfb8a363e2205af2ff06aba69c29f3e2f2aeb2ed66d48eb5` |

`W.OVL` is byte-identical to Borland's `DPMI16BI.OVL` from the Borland
Pascal 7.01 toolchain. `W.EXE` is a DOS-stubbed **NE (New Executable)** image,
the 16-bit protected-mode format emitted by Borland Pascal. Its metadata is
in [`manifests/2.32-W.EXE.json`](manifests/2.32-W.EXE.json).

For comparison, `manifests/2.30-W.EXE.json` describes the 2.30 executable.
That binary was carved from the `INSTALL.COM` PKLITE overlay in the authentic
[`W230.ZIP`](https://github.com/ssg/wolverine/releases/download/2.30/W230.ZIP)
(ZIP SHA-256
`816a7294e713f3b6f3467e37310c5b9618a8977c668de4c5744900ad93a73e35`).
Its SHA-256 is
`0055bb9d446d11bb1e3f38a5edffcfebd2b86e69c35832991a0d571cc2b64b4d`.

## Inspecting `W.EXE`

`re/neinfo.py` is a standard-library-only reader for the parts of NE that
matter here: header, imported-module names, and the segment table.

```text
python re/neinfo.py W.EXE
python re/neinfo.py W.EXE --json
```

The 2.32 executable has 16 segments; the NE header entry is `0001:5D02`, and
the initial stack is `0010:4000`. Selectors are
`0x1000 + 8 * (segment_number - 1)`, which is the numbering used by Ghidra
and in the addresses below.

There is no Turbo Debugger symbol table. The file ends in a small `NB02`
marker, but the `FB52` TDINFO header is absent, so there are no original
procedure names, types, or source-line records to recover directly from the
2.32 `W.EXE`.

## First comparison: 2.30 vs 2.32

The NE segment lengths are a useful map of where the binaries differ:

| Seg | Selector | 2.30 length | 2.32 length | Delta |
| ---: | --- | ---: | ---: | ---: |
| 1 | 1000 | 0x6042 | 0x6060 | +0x1e |
| 2 | 1008 | 0x3ff8 | 0x3fe9 | -0x0f |
| 3 | 1010 | 0xc186 | 0xc184 | -0x02 |
| 4 | 1018 | 0x3fe6 | 0x3ff2 | +0x0c |
| 5 | 1020 | 0x3fc2 | 0x3f9e | -0x24 |
| 6 | 1028 | 0x3fe0 | 0x3fed | +0x0d |
| 7 | 1030 | 0x4dec | 0x4f09 | +0x11d |
| 8 | 1038 | 0x3fac | 0x3ee6 | -0x0c6 |
| 9 | 1040 | 0x4d59 | 0x4d59 | 0 |
| 10 | 1048 | 0x3e2a | 0x3ddc | -0x4e |
| 11 | 1050 | 0x07fb | 0x07fb | 0 |
| 12 | 1058 | 0x3aec | 0x3aec | 0 |
| 13 | 1060 | 0x0e66 | 0x150f | +0x6a9 |
| 14 | 1068 | 0x4802 | 0x4863 | +0x61 |
| 15 | 1070 | 0x44e8 | 0x44e2 | -0x06 |

Segment lengths alone overstate how many routines changed because relocations
and link order move code around. They are a map, not a decompiler.

### QWKE support landed in this delta

The package has the 2.31 transition folded into 2.32. `FILE_ID.DIZ` says that
2.31 added QWKE (extended QWK) support, and `WHATS.NEW` lists the 2.32 fixes:

```text
2.32
~~~~
! A serious QWK bugfix...
+ possibly faster and more stable code.
```

The 2.32 binary contains strings that are absent from 2.30 and are direct
evidence of that work. They are in segment 6, selector `1028`, which begins
with the `WQWK` unit:

| Selector:offset | String |
| --- | --- |
| `1028:067D` | `ne oluyo uleean?` |
| `1028:06A8` | `importing QWK extensions` |
| `1028:06C1` | ` ` (separator literal) |
| `1028:06C3` | `ALIAS` |
| `1028:06C9` | `AREA` |
| `1028:06CE` | `BULL` |
| `1028:06D3` | `: command ignored` |

The data segment also gains `TOREADER.EXT` (`1070:236E`), `TODOOR.TXT`
(`1070:237B`), and `arch.tmp` is added in segment 5 (`1020:35E2`). The names
`TOREADER.EXT`, `ALIAS`, `AREA`, and `BULL` are QWKE concepts; see the public
[QWKE 1.02 specification](https://wmcbrine.com/mmail/specs/qwke.html).

The new code sits in `TQWKPacket.Load`. In 2.32 its body begins at
`1028:06F4` (2.30's equivalent is at `1028:05ED`). After the normal message
loop and `NEWFILES.DAT` check, it opens an optional `TOREADER.EXT`, reads
lines with `IniReadln` (which strips blank/comment lines), splits at the
first space, uppercases the command, and compares it with `ALIAS`, `AREA`,
and `BULL`. `ALIAS` sets `user.Alias`. `AREA` finds an area by number and
maps `a/p/g` to `UserStat`, `L/N/E/I` to `AreaType`, and `A` to `wafAlias`
in `Flags`. `BULL` adds an info message via `AddInfo`. Unknown commands
produce the `": command ignored"` debug message. Two new 256-byte string
locals account for the `0x200` frame growth. The binary never calls `Done`
on the successful `TOREADER.EXT` stream; that leak is preserved too.

One discrepancy is worth checking against real packets: the binary contains
`TODOOR.TXT`, while the published QWKE name is `TODOOR.EXT`. Do not silently
"correct" this without verifying the intended protocol.

### Segment 13 resolved: XStr moved before Objects

The 2.32 segment 13 grows by exactly 0x6a9 bytes because the linker placed
the FatalVision `XStr` unit before `Objects`. The `XStr` code at
`1060:0002` is `0x6a9` bytes, and the old `Objects` code begins at
`1060:06AB`. Comparing with a clean 2.13 build (compiled with the release
switches below) shows `Objects` is unchanged, apart from relocation words
caused by the shifted data segment. In 2.30, `XStr` was at `1048:3797`; in
2.13 it was at `1038:35D0`. This is linker packing, not a new feature.

## How the 2.13 comparison baseline was built

The repository source was compiled unchanged with Borland Pascal 7.01 under
DOSBox. The closest verified switch set for a **2.32-target** build is:

```text
BPC -CP -B -Q -DDPMI -GD -$V- -$G+ -$S- -$A- -$F+
```

`-CP` selects DOS protected mode; `-DDPMI` enables the protected-mode code;
`-$V-` relaxes Borland's default strict var-string checking; 2.32 also used
286 instructions (`-$G+`), no stack checking (`-$S-`), word alignment off
(`-$A-`), and far calls forced (`-$F+`). With these switches, compiled
`XStr` is byte-identical to the `XStr` at the head of 2.32 segment 13 and the
compiled `Objects` is instruction-identical. 2.30 was built with the default
`A+`/`S+` settings instead, so a separate default-switch build is useful
when matching 2.30. The main file is `w/w.pas`; FatalVision's `src` and
`obj` directories are also needed. A detailed map from the 2.13 build anchors
source-unit and source-line addresses while comparing against the stripped
release binaries. The compiler itself is not included here.

## Status and next steps

Verified so far:

- authentic release hashes and the NE layout of both executable snapshots;
- no recoverable TDINFO debug symbols in 2.32;
- the 2.32 QWKE parser and offline-config writer are recovered in
  `w/wqwk.pas` and validated against the binary;
- the 2.32 QWK area-assignment bugfix is recovered and runtime-validated;
- the remaining WQWK source differences are recovered to instruction-shape
  parity; only the unexplained 4-byte Load-frame extra is still open;
- the QText and archive-temp changes are recovered and their compiled units
  match 2.32 instruction shapes;
- the release compiler switches and a reproducible 2.13 comparison baseline
  are known;
- segment-13 growth is explained by linker placement of `XStr`.

Still to do:

- recover the older 2.13→2.30 changes outside WQWK (for example the
  `msginfo.txt` writer and parts of WArch/WProcs/WObjects) and produce a
  complete 2.32-equivalent source tree;
- test additional packet and reply flows.

The apparent Word→LongInt argument widening in the Wolverine call sites is
not a Wolverine source change: the public FatalVision 2.13 `TListViewer`
methods already take `longint`; 2.30 was simply linked against an older
FatalVision variant using word-sized parameters. Rebuilding unchanged
Wolverine source against the public FatalVision tree produces the 2.32
call shapes.
