# Porting plan: Tiger Lake support on a WhateverGreen-derived branch

## Goal
Investigate a maintainable, testable Tiger Lake-U path for Intel NUC11PAHi3 (Core i3-1115G4, physical iGPU 8086:9A78) on macOS Sequoia 15.x, while retaining WhateverGreen's upstream architecture and behavior where valid.

## Why a one-line WEG patch is not a solution
- Upstream WEG currently selects its Intel graphics/framebuffer kexts by CPU generation. Its source handles Ice Lake, then marks Rocket Lake/Alder Lake/Raptor Lake/Arrow Lake unsupported; it does not have Tiger Lake driver paths.
- Upstream WEG's Intel kext registry has no AppleIntelTGLGraphics or AppleIntelTGLGraphicsFramebuffer path.
- WEX contains a large TGL-specific backend surface, not just a PCI-ID allowlist: display boot/handoff, MMIO/register mapping, power, DSB, framebuffer binding, HDMI/DP/Type-C routing, VM/PPGTT, scheduler/wait, recovery and hang diagnostics.
- WEX also has a separate AppleIntelTGLCompat component. Its current source explicitly guards a private ABI for a specific donor framebuffer build and says it is experimental, not a general shim.
- WEX's docs list 9A78 as an implemented Tiger Lake ID, but also state an implemented backend does not mean every ID/connector has hardware validation.

## Reference finding that changes the implementation decision

The InsanelyMac Tiger Lake thread documents an ICLLP-based WEG experiment: route Tiger Lake through the Ice Lake graphics/framebuffer kexts and add fake-ID mappings. It achieved framebuffer loading and a 1536 MB VRAM report, but the author reported no `IntelAccelerator`, no QE/CI/Metal acceleration, and an `Unsupported ICL Sku` panic when trying `-allow3d`. A March 16, 2024 follow-up again reports framebuffer/VRAM detection without acceleration. See [reference analysis](REFERENCE_ANALYSIS_INSANELYMAC_358305.md).

**Decision:** do not adopt the ICLLP dispatch/fake-ID patch as an acceleration fix. A WEG-based port must solve accelerator attachment and hardware execution, not only model matching and framebuffer registration. For stable NUC graphics, the current WEX Tiger Lake backend is the stronger baseline to compare against, while the WEG fork remains a research experiment.

## Proposed work sequence

### Phase A — reproducible baseline
1. Vendor or pin a precise upstream WhateverGreen commit and preserve its license/copyright files.
2. Build unmodified WEG with the supported Xcode/Lilu/MacKernelSDK toolchain before any port.
3. Record binary version, source commit, build configuration, and baseline test results.

### Phase B — port boundary
1. Compare WEG's Intel generation dispatch, device-info model, kext registration, and submodule lifecycle with WEX's platform/device-selection layer.
2. Identify only truly generic patches that can be retained from WEG without changing their hardware assumptions.
3. Treat TGL backend code as a separately reviewed implementation, not as a bulk copy of unrelated platform-specific code.
4. Treat AppleIntelTGLCompat as an independent component with exact donor OS-build/ABI checks. Do not ship or enable it unless its donor contract matches the target Sequoia build.

### Phase C — 9A78 admission and safe initialization
1. Match the physical PCI vendor/device ID and PCI resources; do not infer compatibility from CPU model, SMBIOS, or a spoofed `device-id`.
2. Add an explicit 9A78 profile only after its resource assumptions and memory configuration are represented in tests.
3. Reject unknown/malformed device properties and unsupported register windows without touching hardware.
4. Ensure WEG and any derived plugin are not simultaneously loaded if they would patch the same services.

### Phase D — display path for this NUC
1. Establish the NUC11PAHi3 board's physical DP-to-HDMI converter/PCON route from actual port diagnostics.
2. Keep HPD, EDID detection, connector association, link training, PCON/LSPCON, and final modeset as separate validation results.
3. Do not copy DDI numbers or connector data from a different laptop or from WhateverXe issue reports.
4. Start with one display at 1920x1080 60 Hz; validate reconnect separately.

### Phase E — accelerator qualification
1. Verify exact loaded AppleIntelTGLGraphics and AppleIntelTGLGraphicsFramebuffer versions on the target Sequoia build.
2. Verify the accelerator attaches to the physical iGPU, not only that System Information shows Intel UHD or dynamic VRAM.
3. Run repeated Metal render/compute tests and video decode/encode tests.
4. Reproduce the previously observed GPU hang/reset under sustained workloads and compare kernel logs before and after each isolated change.
5. Test Safari video, display off/on, reconnect and sleep/wake as separate gates.

## Known risk from the NUC diagnostics
The user's previous logs showed `IOAccelEventMachineFast2::checkGPUProgress()` hardware-error signaling, GPU restart attempts, `waitForStamp` timeouts, and a GPU hang summary while SSH remained reachable. This points to a graphics/accelerator failure while the rest of macOS remains alive; it does not establish that HDMI wiring alone is the root cause.

## Current status
- [x] Empty user-owned GitHub repository verified and write access confirmed.
- [x] `experimental/tiger-lake-9a78` branch created.
- [x] Repository scope and upstream audit committed.
- [x] WEG source dispatch and kext registry inspected.
- [x] WEX 9A78 selection, TGL modules, tests, and Compat source inspected.
- [x] InsanelyMac ICLLP experiment audited; its framebuffer/VRAM success but acceleration failure documented.
- [x] Upstream WEG source pinned as a submodule at `17a78749cde13c9fbb4151a6b217266f8c14a478`.
- [x] Experimental WEG source compiled on macOS/Xcode: Debug and Release builds passed in GitHub Actions run 48294020191 (WhateverGreen 1.7.2).
- [x] Historical ICLLP-on-Tiger-Lake experiment implemented for 9A78 only (not a native TGL accelerator backend).
- [ ] Dedicated regression tests for the ICLLP-on-TGL source patch added and passed.
- [ ] Compatibility component built and exact donor ABI verified.
- [ ] NUC11PAHi3 hardware qualification passes.

## Engineering stop conditions
Stop rather than force a boot if the driver cannot prove device identity, MMIO bounds, expected framebuffer ABI, or native ownership. A machine that reaches desktop but GPU-hangs is not considered accelerated/stable. No release artifact should be labeled working until all applicable gates pass.