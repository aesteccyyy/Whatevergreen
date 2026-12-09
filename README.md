# WhateverGreen-TGL Experimental

Experimental development workspace for investigating Intel Tiger Lake Xe-LP support on macOS.

## Target test platform
- Intel NUC11PAHi3
- Intel Core i3-1115G4 (Tiger Lake-U)
- iGPU PCI ID: 8086:9A78
- macOS Sequoia 15.x
- External display: HDMI through the NUC's DP-to-HDMI conversion path

## Scope
This repository is a research fork/workspace. It is **not** a bootable kext release and does not claim working Tiger Lake acceleration.

The goal is to evaluate whether selected Tiger Lake compatibility work can be developed on top of WhateverGreen while preserving upstream WEG behavior and its licensing notices.

## Important technical boundary
WhateverGreen provides GPU patches; it does not independently provide Apple's missing Tiger Lake graphics driver stack. A device-ID spoof, framebuffer property, or `igfxmetal=1` must not be described as proof of hardware acceleration.

WhateverXe is a separate Lilu plugin derived from WhateverGreen, with additional Tiger Lake support code and a separate Apple graphics compatibility/package component. Porting only a few snippets is not equivalent to porting its implementation.

## Development documents
- [Upstream audit for Tiger Lake 9A78](docs/UPSTREAM_AUDIT_TIGER_LAKE_9A78.md)
- [Tiger Lake porting plan](docs/PORTING_PLAN_TIGER_LAKE_9A78.md)
- [InsanelyMac ICLLP experiment analysis](docs/REFERENCE_ANALYSIS_INSANELYMAC_358305.md)
- [Development scope](docs/DEVELOPMENT_SCOPE.md)

## Development rules
1. Keep all experiments on a dedicated branch. Do not replace upstream or default-branch code without review.
2. Preserve upstream copyright and BSD-3-Clause license notices.
3. Do not include Apple's proprietary graphics binaries, firmware, credentials, or machine-specific private logs.
4. Keep per-machine diagnostics and temporary live-observation code out of public source files.
5. Do not publish a kext until it builds reproducibly and passes code-level tests.
6. Hardware qualification must separately verify acceleration, Metal workload stability, display modeset, HDMI output, sleep/wake, and GPU hang behavior.

## References
- https://github.com/acidanthera/WhateverGreen
- https://github.com/b00t0x/WhateverXe
- https://github.com/b00t0x/WhateverXe/blob/main/docs/device-selection.md
