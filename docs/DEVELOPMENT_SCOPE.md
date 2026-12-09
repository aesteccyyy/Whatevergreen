# Development scope

This is a research workspace for the Intel Tiger Lake-U iGPU (PCI ID 8086:9A78) in the Intel NUC11PAHi3 running macOS Sequoia 15.x.

## Required work before any driver build
- Establish a clean baseline from upstream WhateverGreen and document the exact upstream commit.
- Audit WhateverXe's Tiger Lake implementation and its AppleIntelTGLCompat component.
- Separate code that is suitable for a WEG port from components that depend on the Apple driver stack or an independent compatibility kext.
- Preserve physical PCI-ID guards and fail closed for unqualified hardware.
- Build with the upstream-supported toolchain and run regression tests.
- Do not treat device recognition, dynamic VRAM, or a Metal capability string as proof that acceleration is stable.

## Hardware qualification gates
1. Kernel extension loads without dependency/version mismatch.
2. Apple graphics accelerator attaches to the physical iGPU.
3. Metal render and compute workloads complete repeatedly.
4. HDMI link and modeset remain stable at 1920x1080 60 Hz.
5. No GPU hang/reset under Safari video and sustained graphics workloads.
6. Display reconnect and sleep/wake behavior are recorded separately.

This document defines the scope only; it does not assert that any gate has passed.