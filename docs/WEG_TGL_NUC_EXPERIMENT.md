# WEG-TGL NUC experimental driver path

## Target
- Intel NUC11PAHi3
- Intel Core i3-1115G4 (Tiger Lake-U)
- Physical GPU: Intel UHD Xe-LP, PCI ID 8086:9A78
- macOS Sequoia 15.x
- External display: NUC HDMI output (board DP-to-HDMI conversion path)

## What this patch does
This branch applies the historical ICLLP-on-Tiger-Lake experiment to the pinned upstream WhateverGreen source:
1. Adds a Tiger Lake CPU-generation dispatch that reuses WEG's Ice Lake graphics and framebuffer kext registrations (AppleIntelICLGraphics, AppleIntelICLLPGraphicsFramebuffer, optional ICL HP framebuffer).
2. Maps physical Intel device ID 0x9A78 to the Ice Lake ID 0x8A5A in WEG's GPU model table.

The patch is constrained to the NUC's 9A78 device ID. It does not invent a framebuffer connector map or assume the HDMI DDI/PCON route.

## What it does NOT do
This is NOT a native Tiger Lake accelerator implementation. It does not port the WhateverXe Tiger Lake backend, AppleIntelTGLCompat, the graphics package, or the private Apple framebuffer ABI hooks.

The InsanelyMac experiment that inspired this patch reported ICLLP framebuffer loading and 1536 MB VRAM detection, but also reported that IntelAccelerator was absent, QE/CI/Metal acceleration did not work, and -allow3d caused an Unsupported ICL Sku panic. Therefore framebuffer loading and VRAM display must not be treated as success.

## Build
The GitHub Actions workflow WEG NUC ICLLP Experimental Build:
- checks out the pinned WhateverGreen submodule;
- applies this source patch;
- validates that both patches are present;
- builds Debug and Release with the upstream macOS/Xcode toolchain;
- uploads the built WhateverGreen kext ZIP only if compilation succeeds.

The build output is a research artifact, not a release. It has not been hardware-qualified on the NUC.

### Build result (2026-12-09)
- GitHub Actions run: https://github.com/aesteccyyy/Whatevergreen/actions/runs/48294020191
- Result: success; patch application, Debug build, Release build, and artifact upload all passed.
- Kext bundle: as.vit9696.WhateverGreen, version 1.7.2, x86_64.
- Artifact: WEG-NUC11PAHi3-ICLLP-EXPERIMENTAL. It contains the upstream Debug and Release ZIPs.
- The separately packaged Release kext includes a README with test restrictions. Compilation success does not establish GPU acceleration.

## Safe test procedure
1. Keep the working EFI and a bootable USB backup untouched.
2. Test on a separate USB EFI copy only.
3. Do NOT load WhateverGreen and WhateverXe simultaneously; both patch Intel graphics paths. Disable WhateverXe and AppleIntelTGLCompat only in the separate test EFI.
4. Do not add -allow3d for this ICLLP experiment; the reference thread reports an ICL SKU panic with that argument.
5. Do not inject arbitrary AAPL,ig-platform-id, connector indices, DDI mappings, or device-id values beyond the built-in 9A78 -> 8A5A experiment without evidence from this NUC.
6. Roll back to the original EFI immediately if the display disappears, the machine panics, or SSH becomes unavailable.

## Pass/fail criteria
Framebuffer attachment and a reported VRAM value are preliminary only. A successful accelerator test must additionally prove:
- IntelAccelerator attaches to the physical GPU;
- hardware Metal render and compute workloads complete;
- QE/CI is functional;
- video decode/encode is checked independently;
- no IOAccelEventMachineFast2 hardware errors, waitForStamp timeouts, or GPU restart/hang events occur;
- HDMI 1920x1080 60 Hz remains stable through display off/on and reconnect.

A successful build does not prove any of these hardware gates. This patch is retained as an experiment until they pass.