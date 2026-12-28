# Reverse-engineering notes for the released Wolverine binaries

This directory is an initial, reproducible record of the binary archaeology
needed to compare the source snapshot in this repository with the last
released Wolverine binaries. It is **not** a claim that the 2.32 source has
already been recovered.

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
`1028:06F4` (2.30's equivalent is at `1028:05ED`). The added code opens an
optional `TOREADER.EXT`, reads lines after the normal QWK message loop, and
compares directive tokens with `ALIAS`, `AREA`, and `BULL`. The decompiled
area-handling branch maps flag letters `A`, `E`, `I`, `L`, `N`, `a`, `g`, and
`p` onto area fields. Unknown directives produce the
`": command ignored"` debug message. This is consistent with the QWKE area
flags in the published specification.

One discrepancy is worth checking against real packets: the binary contains
`TODOOR.TXT`, while the published QWKE name is `TODOOR.EXT`. Do not silently
"correct" this without verifying the intended protocol.

### Segment 13

The 2.32 segment 13 grows by exactly 0x6a9 bytes. Its printable-string offsets
are the old `Objects` offsets plus 0x6a9, suggesting additional linked code
was placed before the familiar object-runtime code. This is an open lead, not
yet a recovered change.

## How the 2.13 comparison baseline was built

The repository source was compiled unchanged with Borland Pascal 7.01 under
DOSBox. The important flags were:

```text
BPC -CP -B -Q -DDPMI -$V- -GD ...
```

`-CP` selects DOS protected mode; `-DDPMI` enables the protected-mode code;
`-$V-` relaxes Borland's default strict var-string checking. The main file is
`w/w.pas`; FatalVision's `src` and `obj` directories are also needed. A
detailed map from this build was used to anchor source-unit and source-line
addresses while comparing against the stripped release binaries. The
compiler itself is not included here.

## Status and next steps

Verified so far:

- authentic release hashes and the NE layout of both executable snapshots;
- no recoverable TDINFO debug symbols in 2.32;
- the 2.32 QWKE parser and its new literals, including its location in
  `TQWKPacket.Load`;
- a reproducible source-build baseline for matching source routines.

Still to do:

- recover the complete 2.31/2.32 `WQWK` diff, including the 2.32 bugfix and
  reply-side changes;
- map the other changed segments back to their units and source lines;
- turn the verified behavior into compilable Pascal, then test it against
  QWK/QWKE packets and compare with the shipped 2.32 executable.
