#!/usr/bin/env python3
"""Inspect the 16-bit New Executable produced by Borland Pascal 7.

Wolverine 2.30 and 2.32 ship a DOS extended program whose payload is an NE
(New Executable) image.  The file begins with a DOS stub; e_lfanew points to
the NE header.  This script reports the metadata that is useful when matching
the released binary against a source build.

Usage:
    python neinfo.py W.EXE
    python neinfo.py W.EXE --json

Only the Python standard library is required.
"""

import argparse
import hashlib
import json
import os
import struct


FIRST_SELECTOR = 0x1000


class NEImage:
    def __init__(self, path):
        self.path = path
        self.data = open(path, "rb").read()
        if self.data[:2] != b"MZ":
            raise ValueError("not an MZ executable")
        self.ne_offset = struct.unpack_from("<I", self.data, 0x3C)[0]
        if self.data[self.ne_offset:self.ne_offset + 2] != b"NE":
            raise ValueError("not an NE executable")
        self._parse()

    def _u16(self, offset):
        return struct.unpack_from("<H", self.data, self.ne_offset + offset)[0]

    def _pstring(self, offset):
        length = self.data[offset]
        return self.data[offset + 1:offset + 1 + length].decode("latin-1")

    def _parse(self):
        ne = self.ne_offset
        self.linker_version, self.linker_revision = self._u16(2) & 0xFF, self._u16(2) >> 8
        entry_offset, entry_length = self._u16(4), self._u16(6)
        self.flags = self._u16(0x0C)
        self.autodata_segment = self._u16(0x0E)
        self.local_heap_size = self._u16(0x10)
        self.stack_size = self._u16(0x12)
        self.entry_ip, self.entry_cs, self.stack_sp, self.stack_ss = (
            self._u16(0x14), self._u16(0x16), self._u16(0x18), self._u16(0x1A))
        segment_count, module_count, nonresident_name_length = (
            self._u16(0x1C), self._u16(0x1E), self._u16(0x20))
        segment_table, resource_table, resident_names, module_refs, import_names = (
            self._u16(0x22), self._u16(0x24), self._u16(0x26),
            self._u16(0x28), self._u16(0x2A))
        sector_shift = self._u16(0x32)
        self.target_os = self.data[ne + 0x36]

        self.modules = []
        for index in range(module_count):
            offset = self._u16(module_refs + 2 * index)
            self.modules.append(self._pstring(ne + import_names + offset))

        self.segments = []
        for index in range(segment_count):
            file_offset, length, flags, min_alloc = struct.unpack_from(
                "<HHHH", self.data, ne + segment_table + 8 * index)
            file_offset <<= sector_shift
            if not length and file_offset:
                length = 0x10000
            relocations = 0
            if flags & 0x100 and file_offset:
                relocations = struct.unpack_from("<H", self.data, file_offset + length)[0]
            self.segments.append({
                "number": index + 1,
                "selector": f"{FIRST_SELECTOR + 8 * index:#06x}",
                "file_offset": f"{file_offset:#08x}",
                "length": f"{length:#06x}",
                "flags": f"{flags:#06x}",
                "min_alloc": f"{min_alloc or 0x10000:#06x}",
                "relocations": relocations,
                "kind": "data" if flags & 1 else "code",
            })

        self.entry_table_offset = entry_offset
        self.entry_table_length = entry_length
        self.resident_names_offset = resident_names
        self.import_names_offset = import_names

    @property
    def sha256(self):
        return hashlib.sha256(self.data).hexdigest()

    def describe(self):
        result = {
            "path": os.path.basename(self.path),
            "size": len(self.data),
            "sha256": self.sha256,
            "kind": "NE",
            "ne_header_offset": f"{self.ne_offset:#x}",
            "linker_version": f"{self.linker_version}.{self.linker_revision}",
            "flags": f"{self.flags:#x}",
            "target_os": self.target_os,
            "autodata_segment": self.autodata_segment,
            "entry": f"{self.entry_cs:#04x}:{self.entry_ip:#04x}",
            "stack": f"{self.stack_ss:#04x}:{self.stack_sp:#04x}",
            "segment_count": len(self.segments),
            "modules": self.modules,
            "segments": self.segments,
        }
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    info = NEImage(args.binary).describe()
    if args.json:
        print(json.dumps(info, indent=2))
        return
    print(f"{info['path']}: {info['size']} bytes, SHA-256 {info['sha256']}")
    print(f"NE header {info['ne_header_offset']}, linker {info['linker_version']}, "
          f"flags {info['flags']}, target OS {info['target_os']}")
    print(f"entry {info['entry']}, initial stack {info['stack']}, "
          f"autodata segment {info['autodata_segment']}")
    print("modules: " + ", ".join(info["modules"]))
    print("seg  selector  file offset  length    relocs  kind")
    for segment in info["segments"]:
        print(f"{segment['number']:>3}  {segment['selector']:>8}  "
              f"{segment['file_offset']:>11}  {segment['length']:>7}  "
              f"{segment['relocations']:>6}  {segment['kind']}")


if __name__ == "__main__":
    main()
