#!/usr/bin/env python3
"""Apply the InsanelyMac ICLLP-on-Tiger-Lake WEG experiment for PCI ID 8086:9A78.

This reproduces the source-level changes from the reference thread. It is not a
native Tiger Lake accelerator implementation and does not claim QE/CI/Metal.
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
    "\t\t\t// EXPERIMENTAL: reuse the Ice Lake-LP driver path as in the reference.\n"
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
    "\t// Reference-thread Tiger Lake model mapping for the NUC's 9A78 iGPU.\n"
    "\t{ 0x9A78, 0x8A5A, \"Intel Iris Xe Graphics\" },\n"
    "\t// Reserved/unused/generic Ice Lake },"
)

OLD_FB = (
    "\t\telse if (cpuGeneration == CPUInfo::CpuGeneration::IceLake) {\n"
    "\t\t\t// FIXME: Need to address possible circumstance of both ICL kexts loaded at the same time\n"
    "\t\t\tif (callbackIGFX->currentFramebuffer->loadIndex != KernelPatcher::KextInfo::Unloaded)\n"
    "\t\t\t\tsuccess = applyPlatformInformationListPatch(framebufferId, static_cast<FramebufferICLLP *>(gPlatformInformationList));\n"
    "\t\t\telse if (callbackIGFX->currentFramebufferOpt->loadIndex != KernelPatcher::KextInfo::Unloaded)\n"
    "\t\t\t\tsuccess = applyPlatformInformationListPatch(framebufferId, static_cast<FramebufferICLHP *>(gPlatformInformationList));\n"
    "\t\t}\n\n\t\tif (success)"
)
NEW_FB = (
    "\t\telse if (cpuGeneration == CPUInfo::CpuGeneration::IceLake) {\n"
    "\t\t\t// FIXME: Need to address possible circumstance of both ICL kexts loaded at the same time\n"
    "\t\t\tif (callbackIGFX->currentFramebuffer->loadIndex != KernelPatcher::KextInfo::Unloaded)\n"
    "\t\t\t\tsuccess = applyPlatformInformationListPatch(framebufferId, static_cast<FramebufferICLLP *>(gPlatformInformationList));\n"
    "\t\t\telse if (callbackIGFX->currentFramebufferOpt->loadIndex != KernelPatcher::KextInfo::Unloaded)\n"
    "\t\t\t\tsuccess = applyPlatformInformationListPatch(framebufferId, static_cast<FramebufferICLHP *>(gPlatformInformationList));\n"
    "\t\t}\n"
    "\t\telse if (cpuGeneration == CPUInfo::CpuGeneration::TigerLake)\n"
    "\t\t\tsuccess = applyPlatformInformationListPatch(framebufferId, static_cast<FramebufferICLLP *>(gPlatformInformationList));\n\n\t\tif (success)"
)

OLD_HDMI = (
    "\telse if (cpuGeneration == CPUInfo::CpuGeneration::IceLake) {\n"
    "\t\t// FIXME: Need to address possible circumstance of both ICL kexts loaded at the same time\n"
    "\t\tif (callbackIGFX->currentFramebuffer->loadIndex != KernelPatcher::KextInfo::Unloaded)\n"
    "\t\t\tsuccess = applyDPtoHDMIPatch(framebufferId, static_cast<FramebufferICLLP *>(gPlatformInformationList));\n"
    "\t\telse if (callbackIGFX->currentFramebufferOpt->loadIndex != KernelPatcher::KextInfo::Unloaded)\n"
    "\t\t\tsuccess = applyDPtoHDMIPatch(framebufferId, static_cast<FramebufferICLHP *>(gPlatformInformationList));\n"
    "\t}\n\n\tif (success)"
)
NEW_HDMI = (
    "\telse if (cpuGeneration == CPUInfo::CpuGeneration::IceLake) {\n"
    "\t\t// FIXME: Need to address possible circumstance of both ICL kexts loaded at the same time\n"
    "\t\tif (callbackIGFX->currentFramebuffer->loadIndex != KernelPatcher::KextInfo::Unloaded)\n"
    "\t\t\tsuccess = applyDPtoHDMIPatch(framebufferId, static_cast<FramebufferICLLP *>(gPlatformInformationList));\n"
    "\t\telse if (callbackIGFX->currentFramebufferOpt->loadIndex != KernelPatcher::KextInfo::Unloaded)\n"
    "\t\t\tsuccess = applyDPtoHDMIPatch(framebufferId, static_cast<FramebufferICLHP *>(gPlatformInformationList));\n"
    "\t}\n"
    "\telse if (cpuGeneration == CPUInfo::CpuGeneration::TigerLake)\n"
    "\t\tsuccess = applyDPtoHDMIPatch(framebufferId, static_cast<FramebufferICLLP *>(gPlatformInformationList));\n\n\tif (success)"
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
        raise RuntimeError('Refusing to patch ' + label + ': expected one exact upstream anchor, found ' + str(count))
    if check_only:
        print('[ready] ' + label)
        return
    path.write_text(data.replace(old, new, 1), encoding='utf-8')
    print('[patched] ' + label)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if not WEG.is_dir():
        print('Missing upstream submodule. Run: git submodule update --init --recursive', file=sys.stderr)
        return 2
    patch(IGFX, OLD_IGFX, NEW_IGFX, 'Tiger Lake -> ICLLP graphics dispatch', args.check)
    patch(MODEL, OLD_MODEL, NEW_MODEL, '8086:9A78 -> 8A5A model mapping', args.check)
    patch(IGFX, OLD_FB, NEW_FB, 'Tiger Lake ICLLP framebuffer patch dispatch', args.check)
    patch(IGFX, OLD_HDMI, NEW_HDMI, 'Tiger Lake ICLLP HDMI autopatch dispatch', args.check)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
