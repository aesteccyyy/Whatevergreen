#!/usr/bin/env python3
"""Apply the first fail-closed native Tiger Lake driver handoff experiment.

This is NOT a QE/CI/Metal backend. It registers Apple's native TGL kext pair
with WEG and prevents WEG's ICL-specific generic framebuffer/submodule patches
from being applied to TGL binaries. The Apple accelerator remains unmodified.
"""
from pathlib import Path
import argparse
import sys

ROOT = Path(__file__).resolve().parents[1]
WEG = ROOT / "upstream" / "WhateverGreen" / "WhateverGreen"
IGFX_CPP = WEG / "kern_igfx.cpp"
KEXTS_CPP = WEG / "kern_igfx_kexts.cpp"
KEXTS_HPP = WEG / "kern_igfx_kexts.hpp"

PATCHES = [
    (
        KEXTS_CPP,
        'static const char *pathIntelICLHPFb[] { "/System/Library/Extensions/AppleIntelICLHPGraphicsFramebuffer.kext/Contents/MacOS/AppleIntelICLHPGraphicsFramebuffer" };',
        'static const char *pathIntelICLHPFb { "/System/Library/Extensions/AppleIntelICLHPGraphicsFramebuffer.kext/Contents/MacOS/AppleIntelICLHPGraphicsFramebuffer" };\n'
        'static const char *pathIntelTGL { "/System/Library/Extensions/AppleIntelTGLGraphics.kext/Contents/MacOS/AppleIntelTGLGraphics" };\n'
        'static const char *pathIntelTGLFb { "/System/Library/Extensions/AppleIntelTGLGraphicsFramebuffer.kext/Contents/MacOS/AppleIntelTGLGraphicsFramebuffer" };',
        "Register native Apple Tiger Lake kext executable paths",
    ),
    (
        KEXTS_CPP,
        'KernelPatcher::KextInfo kextIntelICLHPFb { "com.apple.driver.AppleIntelICLHPGraphicsFramebuffer", pathIntelICLHPFb, arrsize(pathIntelICLHPFb), {}, {}, KernelPatcher::KextInfo::Unloaded };',
        'KernelPatcher::KextInfo kextIntelICLHPFb { "com.apple.driver.AppleIntelICLHPGraphicsFramebuffer", pathIntelICLHPFb, arrsize(pathIntelICLHPFb), {}, {}, KernelPatcher::KextInfo::Unloaded };\n'
        'KernelPatcher::KextInfo kextIntelTGL { "com.apple.driver.AppleIntelTGLGraphics", pathIntelTGL, arrsize(pathIntelTGL), {}, {}, KernelPatcher::KextInfo::Unloaded };\n'
        'KernelPatcher::KextInfo kextIntelTGLFb { "com.apple.driver.AppleIntelTGLGraphicsFramebuffer", pathIntelTGLFb, arrsize(pathIntelTGLFb), {}, {}, KernelPatcher::KextInfo::Unloaded };',
        "Register native Apple Tiger Lake kext identities",
    ),
    (
        KEXTS_HPP,
        "extern KernelPatcher::KextInfo kextIntelICLHPFb;",
        "extern KernelPatcher::KextInfo kextIntelICLHPFb;\n"
        "extern KernelPatcher::KextInfo kextIntelTGL;\n"
        "extern KernelPatcher::KextInfo kextIntelTGLFb;",
        "Expose native Tiger Lake kext descriptors",
    ),
    (
        IGFX_CPP,
        "\t\tcase CPUInfo::CpuGeneration::CometLake:",
        "\t\tcase CPUInfo::CpuGeneration::TigerLake:\n"
        "\t\t\t// Experimental native-driver handoff only. Do not route TGL to ICLLP.\n"
        "\t\t\tcurrentGraphics = &kextIntelTGL;\n"
        "\t\t\tcurrentFramebuffer = &kextIntelTGLFb;\n"
        "\t\t\tbreak;\n"
        "\t\tcase CPUInfo::CpuGeneration::CometLake:",
        "Select Apple's native Tiger Lake driver pair",
    ),
    (
        IGFX_CPP,
        "\tauto cpuGeneration = BaseDeviceInfo::get().cpuGeneration;\n\n\tif (info->videoBuiltin && !gPlatformGraphicsSupported) {",
        "\tauto cpuGeneration = BaseDeviceInfo::get().cpuGeneration;\n\n"
        "\t// The ICLLP framebuffer table and generic WEG submodules are not a TGL backend.\n"
        "\t// Restrict this first experiment to the NUC's physical 8086:9A78 GPU and opt-in boot arg.\n"
        "\tif (cpuGeneration == CPUInfo::CpuGeneration::TigerLake) {\n"
        "\t\tauto gpu = OSDynamicCast(IOPCIDevice, info->videoBuiltin);\n"
        "\t\tconst bool targetGPU = gpu && gpu->configRead16(0) == 0x8086 && gpu->configRead16(2) == 0x9A78;\n"
        "\t\tif (!targetGPU || !checkKernelArgument(\"-igfxtgl-native\")) {\n"
        "\t\t\tSYSLOG(\"igfx\", \"Tiger Lake native handoff is disabled (requires physical 8086:9A78 and -igfxtgl-native)\");\n"
        "\t\t\tif (currentGraphics) currentGraphics->switchOff();\n"
        "\t\t\tif (currentFramebuffer) currentFramebuffer->switchOff();\n"
        "\t\t\treturn;\n"
        "\t\t}\n"
        "\t\tSYSLOG(\"igfx\", \"Tiger Lake native-driver handoff selected for physical 8086:9A78; accelerator backend still pending\");\n"
        "\t\treturn;\n"
        "\t}\n\n\tif (info->videoBuiltin && !gPlatformGraphicsSupported) {",
        "Fail closed before applying non-TGL framebuffer patches",
    ),
    (
        IGFX_CPP,
        "\tauto cpuGeneration = BaseDeviceInfo::get().cpuGeneration;\n\n\tif (currentGraphics && currentGraphics->loadIndex == index) {",
        "\tauto cpuGeneration = BaseDeviceInfo::get().cpuGeneration;\n\n"
        "\t// Do not run WEG's ICL accelerator/framebuffer patch modules on native TGL binaries.\n"
        "\t// This handoff alone does not enable QE/CI or Metal; it only avoids the known-wrong ICL path.\n"
        "\tif (cpuGeneration == CPUInfo::CpuGeneration::TigerLake) {\n"
        "\t\tif ((currentGraphics && currentGraphics->loadIndex == index) ||\n"
        "\t\t\t(currentFramebuffer && currentFramebuffer->loadIndex == index)) {\n"
        "\t\t\tSYSLOG(\"igfx\", \"native Tiger Lake kext observed without WEG accelerator patches; full backend pending\");\n"
        "\t\t\treturn true;\n"
        "\t\t}\n"
        "\t\treturn false;\n"
        "\t}\n\n\tif (currentGraphics && currentGraphics->loadIndex == index) {",
        "Prevent ICL-specific patch dispatch on native TGL kexts",
    ),
]

def apply(path: Path, old: str, new: str, label: str, check: bool) -> None:
    if not path.is_file():
        raise RuntimeError(f"Missing source file: {path}")
    source = path.read_text(encoding="utf-8")
    if new in source:
        print(f"[already applied] {label}")
        return
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"Refusing {label}: expected exactly one anchor, found {count}")
    if check:
        print(f"[ready] {label}")
        return
    path.write_text(source.replace(old, new, 1), encoding="utf-8")
    print(f"[patched] {label}")

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify patch anchors without writing")
    args = parser.parse_args()
    if not WEG.is_dir():
        print("Missing WEG submodule. Run: git submodule update --init --recursive", file=sys.stderr)
        return 2
    for patch in PATCHES:
        apply(*patch, args.check)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
