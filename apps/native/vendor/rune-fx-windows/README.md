# Rune effects for the Windows compositor

This package contains the Windows runtime files from [Rune's rune-fx at af5ce6e7](https://github.com/anomalyco/rune/tree/af5ce6e7c3c487d66afcb47040914f4d8419bacd/crates/rune-fx) under the [original MIT license](LICENSE). It is a private path dependency of `compound-design-render`. Other targets use the pinned upstream crate. The copy excludes the upstream test harness, examples and Metal and Vulkan archives. Run the tests in the parent native workspace.

## Local change

The flat part of a glass lens has zero slope. On Windows, evaluating the trigonometric expression at that point can produce a tiny signed value. The rim calculation raises it to a fractional power. This softened a sharp color boundary even when blur was set to zero. In `src/shaders/distort.wgsl`, `bend_at` returns exactly zero at and beyond the bevel. The curved part keeps the upstream formula.

Rune matches precompiled shaders by source bytes. The Windows compositor registers the WGSL compiler before constructing the effects renderer. The edited shader then compiles locally. Keep the unmodified DXBC archive binary and WGSL sources LF-terminated so the other shaders can still use the archive.

## Updating Rune

Compare the upstream `crates/rune-fx/src` at the new pin with this directory. Refresh the Windows runtime, license, archive, table and pinned manifest dependencies together. Drop this package and use the upstream dependency for Windows when the upstream shader supplies the same behavior. From `apps/native`, run `cargo test --locked -p compound-design-render design_materials_apply_brightness_under_a_zero_blur_lens` on Windows, then run the full workspace tests.
