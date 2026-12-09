# Reference analysis — InsanelyMac Tiger Lake / ICLLP experiment

Reference thread: https://www.insanelymac.com/forum/topic/358305-iris-xe-igpu-on-tiger-lake-successfully-loaded-icllp-frambuffer-and-vram-also-recognizes-1536mb-however-some-issues/

Original post date: 2023-12-22. Relevant follow-up by the author: 2024-03-16.

## What the experiment changed
The author modified WhateverGreen source to route `CPUInfo::CpuGeneration::TigerLake` through the Ice Lake graphics path: `kextIntelICL`, `kextIntelICLLPFb`, `kextIntelICLHPFb`, and `modDVMTCalcFix.available = true`.

The author also added Tiger Lake GPU model entries in `kern_model.cpp`. The later mapping listed `9A78` with fake ID `8A5A`; the thread also describes using an ICL-family fake CPUID and experimenting with platform/device IDs. These are distinct mechanisms and must not be confused with native Tiger Lake driver support.

Related source commits linked by the thread:
- https://github.com/lshbluesky/WhateverGreen/commit/a091c30109209265245b9bd2f85f38bcf6e9e158 — adds Tiger Lake CPU-generation dispatch to the ICL graphics/framebuffer stack.
- https://github.com/lshbluesky/WhateverGreen/commit/f757d2866abc1559bab750948b4ea667c5eb89fb — adds a Tiger Lake GPU model ID.
- https://github.com/lshbluesky/WhateverGreen/commit/0119aa85860271370f914935b38082fed117760d — maps multiple Tiger Lake IDs, including 9A78, to Ice Lake fake IDs.

## Observed outcomes and limitations
- The original report shows ICLLP framebuffer loading and 1536 MB VRAM recognition.
- The author explicitly reports that `IntelAccelerator` was absent from IORegistry and QE/CI/Metal acceleration did not work.
- `-allow3d` triggered an `Unsupported ICL Sku` kernel panic in the reported setup.
- `-igfxcdc` helped get past an unsupported CD Clock Frequency failure; that is a clock compatibility workaround, not proof of accelerator support.
- Raising DVMT allocation removed an insufficient-stolen-memory message in the author's system, but did not resolve the `-allow3d` ICL SKU panic.
- In the author's March 16, 2024 follow-up, a test booted with the ICLLP framebuffer and 1536 MB VRAM after `-igfxcdc`; however, the author again stated that graphics acceleration did not work.
- The reported machine was a laptop with an internal eDP panel. Its black-screen, connector-index, and backlight issues are not directly transferable to the NUC11PAHi3's external HDMI path.

## Implication for NUC11PAHi3 (8086:9A78)
This is useful proof that WEG can be modified to make macOS load an ICLLP framebuffer on at least one Tiger Lake system. It is also direct evidence that framebuffer binding and reported VRAM are insufficient to establish QE/CI or Metal acceleration.

Do not blindly transplant the ICLLP dispatch/fake-ID approach into this NUC's experimental branch and call it a fix. The NUC's earlier logs already showed Apple Tiger Lake graphics/framebuffer kexts loaded under WhateverXe, followed by GPU hang / reset / waitForStamp failures. Replacing that path with the ICLLP stack may regress to a framebuffer-only state without solving the GPU engine failure.

## Engineering decision
1. Keep the ICLLP-based WEG patch as a historical experiment/reference only; do not merge it as an acceleration fix.
2. If WEG remains the chosen research target, the next implementation work must explain and test the missing accelerator attachment and unsupported SKU checks, not only add CPU/device IDs.
3. For the practical goal of stable graphics on this NUC, compare against the current WhateverXe Tiger Lake backend and focus on the specific GPU hang and external HDMI/PCON route. This is currently the more evidence-supported route because WEX has a dedicated Tiger Lake backend and explicitly lists 9A78; it still requires hardware validation on this NUC.
4. Keep framebuffer/VRAM detection, accelerator attachment, Metal rendering, video decode, display modeset, and GPU stability as separate pass/fail criteria.

## Sources
- InsanelyMac original post and March 2024 follow-up: https://www.insanelymac.com/forum/topic/358305-iris-xe-igpu-on-tiger-lake-successfully-loaded-icllp-frambuffer-and-vram-also-recognizes-1536mb-however-some-issues/
- WhateverXe device selection: https://github.com/b00t0x/WhateverXe/blob/main/docs/device-selection.md
- WhateverXe compatibility and known issues: https://github.com/b00t0x/WhateverXe/blob/main/README.md