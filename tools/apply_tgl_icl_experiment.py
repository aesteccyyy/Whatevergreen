#!/usr/bin/env python3
"""Apply the explicitly experimental ICLLP-on-Tiger-Lake WEG patch.

This is a framebuffer/driver-selection experiment for PCI ID 8086:9A78.
It is not a complete Tiger Lake graphics backend and does not claim QE/CI/Metal.
"""
from pathlib import Path
import argparse
import sys

ROOT = Path(__file__).resolve().parents[1]
WEG = ROOT / 'upstream' / 'WhateverGreen'
IGFX = WEG / 'WhateverGreen' / 'kern_igfx.cpp'
MODEL = WEG / 'WhateverGreen' / 'kern_model.cpp'

OLD_IGFX = (
    "\t\tcase CPUInfo::CpuGeneration::IceLake:\n"
    "\t\t\tsupportsGuCFirmware = true;\n"
    "\t\t\tcurrentGraphics = &kextIntelICL;\n"
    "\t\t\tcurrentFramebuffer = &kextIntelICLLPFb;\n"
    "\t\t\tcurrentFramebufferOpt = &kextIntelICLHPFb;\n"
    "\t\t\tmodDVMTCalcFix.available = true;\n"
    "\t\t\tbreak;\n"
    "\t\tcase CPUInfo::CpuGeneration::CometLake:"
)

NEW_IGFX = (
    "\t\tcase CPUInfo::CpuGeneration::IceLake:\n"
    "\t\t\tsupportsGuCFirmware = true;\n"
    "\t\t\tcurrentGraphics = &kextIntelICL;\n"
    "\t\t\tcurrentFramebuffer = &kextIntelICLLPFb;\n"
    "\t\t\tcurrentFramebufferOpt = &kextIntelICLHPFb;\n"
    "\t\t\tmodDVMTCalcFix.available = true;\n"
    "\t\t\tbreak;\n"
    "\t\tcase CPUInfo::CpuGeneration::TigerLake:\n"
    "\t\t\t// EXPERIMENTAL ONLY: reuse the Ice Lake-LP driver path.\n"
    "\t\t\t// This may load a framebuffer, but does not implement the Tiger Lake\n"
    "\t\t\t// accelerator backend and must not be treated as QE/CI/Metal support.\n"
    "\t\t\tsupportsGuCFirmware = true;\n"
    "\t\t\tcurrentGraphics = &kextIntelICL;\n"
    "\t\t\tcurrentFramebuffer = &kextIntelICLLPFb;\n"
    "\t\t\tcurrentFramebufferOpt = &kextIntelICLHPFb;\n"
    "\t\t\tmodDVMTCalcFix.available = true;\n"
    "\t\t\tbreak;\n"
    "\t\tcase CPUInfo::CpuGeneration::CometLake:"
)

OLD_MODEL = (
    "\t{ 0x8A5C, 0x0000, \"Intel Iris Plus Graphics\" },\n"
    "\t// Reserved/unused/generic Ice Lake },"
)

NEW_MODEL = (
    "\t{ 0x8A5C, 0x0000, \"Intel Iris Plus Graphics\" },\n"
    "\t// Experimental Tiger Lake-U mapping for the ICLLP compatibility test.\n"
    "\t// This model spoof is not native Tiger Lake accelerator support.\n"
    "\t{ 0x9A78, 0x8A5A, \"Intel Iris Xe Graphics\" },\n"
    "\t// Reserved/unused/generic Ice Lake },"
)

def patch(path: Path, old: str, new: str, label: str, check_only: bool) -> None:
    if not path.is_file():
        raise RuntimeError('Missing upstream source file: ' + str(path))
    data = path.read_text(encoding='utf-8')
    if new in data:
        print('[already applied] ' + label)
        return
    count = data.count(old)
    if count != 1:
        raise RuntimeError('Refusing to patch ' + label + ': expected one exact upstream anchor, found ' + str(count) + '. The pinned source may have changed.')
    if check_only:
        print('[ready] ' + label)
        return
    path.write_text(data.replace(old, new, 1), encoding='utf-8')
    print('[patched] ' + label)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='check patch anchors without writing')
    args = parser.parse_args()
    if not WEG.is_dir():
        print('Missing upstream submodule. Run: git submodule update --init --recursive', file=sys.stderr)
        return 2
    patch(IGFX, OLD_IGFX, NEW_IGFX, 'Tiger Lake -> experimental ICLLP graphics path', args.check)
    patch(MODEL, OLD_MODEL, NEW_MODEL, '8086:9A78 model mapping -> 8A5A', args.check)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())