# Upstream code audit: Tiger Lake-U 9A78

Audit date: 2026-12-09

## Target
- Machine: Intel NUC11PAHi3
- CPU: Intel Core i3-1115G4, Tiger Lake-U
- Physical iGPU PCI ID: 8086:9A78
- macOS target: Sequoia 15.x

## Findings from upstream source

### WhateverGreen
The current upstream `WhateverGreen/ kern_igfx.cpp` generation dispatch has an Ice Lake path, then marks Rocket Lake, Alder Lake, Raptor Lake and Arrow Lake unsupported. It does not define a Tiger Lake-specific graphics/framebuffer kext pair in `kern_igfx_kexts.cpp`. Its Intel kext paths include the legacy families through Ice Lake, not AppleIntelTGLGraphics / AppleIntelTGLGraphicsFramebuffer.

Relevant upstream files:
- https://github.com/acidanthera/WhateverGreen/blob/master/WhateverGreen/kern_igfx.cpp
- https://github.com/acidanthera/WhateverGreen/blob/master/WhateverGreen/kern_igfx_kexts.cpp

### WhateverXe
WhateverXe's current device-selection documentation lists `9A78` among Tiger Lake-U/H35/H45 IDs with an implemented backend. The same documentation warns that an implemented backend does not mean every ID or connector has been hardware validated.

WhateverXe's README lists Sequoia 15.8.x and reports Tiger Lake-U mini-PC testing, including two 1080p60 displays. Its known-issues section still reports display reconnection problems and possible GPU hangs under some compute/video workloads.

Relevant upstream files:
- https://github.com/b00t0x/WhateverXe/blob/main/docs/device-selection.md
- https://github.com/b00t0x/WhateverXe/blob/main/README.md

### Scope of the implementation gap
The WhateverXe tree contains a substantial Tiger Lake implementation surface (multiple `kern_tgl_*` modules), plus a separate `AppleIntelTGLCompat` component. The compatibility source identifies itself as a private ABI for a specific macOS TGL framebuffer build and explicitly labels itself experimental, not a general shim. This is not safely reproduced by adding a PCI ID or copying a single framebuffer patch.

Relevant upstream source:
- https://github.com/b00t0x/WhateverXe/blob/main/AppleIntelTGLCompat/AppleIntelTGLCompat.cpp

## Engineering decision
Do not add a speculative `TigerLake` case to WEG's CPU-generation switch and point it at Ice Lake kexts. That would create a misleading build and could cause a black screen or GPU hang. Do not claim `igfxmetal=1`, a device-ID spoof, or a VRAM number proves acceleration.

Before a code port is attempted, the implementation must be decomposed into:
1. WEG-compatible generic patches that can be upstreamed or adapted without changing unsupported platform assumptions.
2. Tiger Lake driver/backend logic that is not present in WEG.
3. Apple driver compatibility hooks that require exact OS build/ABI matching.
4. Display output handling for this NUC's physical DP-to-HDMI conversion path.

## Device-specific validation gates
1. Confirm firmware DVMT pre-allocation and PCI resources from the NUC.
2. Confirm the loaded Apple TGL graphics and framebuffer bundle IDs/versions match the Sequoia build.
3. Confirm accelerator attachment and hardware rendering with repeatable Metal tests.
4. Validate HDMI modeset and 1080p60 stability separately from GPU acceleration.
5. Reproduce and eliminate GPU hang/reset under Safari video and sustained workload.
6. Test monitor reconnect and sleep/wake independently.

## Status
- [x] User-owned repository checked; writable permission confirmed.
- [x] Isolated `experimental/tiger-lake-9a78` branch created.
- [x] Upstream WEG and WEX code structure inspected.
- [x] Physical device ID 9A78 found in WEX device selection.
- [ ] WEG-compatible patch set identified and designed.
- [ ] Source implementation completed.
- [ ] Build completed on supported macOS/Xcode environment.
- [ ] CPU tests and regression checks passed.
- [ ] NUC hardware qualification passed.

This audit is documentation only. It is not a kext, build artifact, or claim of working acceleration.