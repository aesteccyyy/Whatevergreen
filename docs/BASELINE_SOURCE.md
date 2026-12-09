# Pinned upstream baseline

The upstream WhateverGreen source is tracked as a Git submodule at:

- Path: `upstream/WhateverGreen`
- Repository: https://github.com/acidanthera/WhateverGreen
- Pinned commit: `17a78749cde13c9fbb4151a6b217266f8c14a478`
- Upstream commit page: https://github.com/acidanthera/WhateverGreen/commit/17a78749cde13c9fbb4151a6b217266f8c14a478

## Checkout

Clone this repository with submodules:

```sh
git clone --recurse-submodules --branch experimental/tiger-lake-9a78 https://github.com/aesteccyyy/Whatevergreen.git
```

Or initialize the submodule after cloning:

```sh
git submodule update --init --recursive
```

This gives a clean, immutable upstream baseline. Experimental Tiger Lake changes must be developed as patches/commits on the user's branch, never by modifying the upstream repository. This pin is a source baseline only; no Tiger Lake code has been ported or hardware-qualified yet.
