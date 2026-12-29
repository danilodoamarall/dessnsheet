# Graphics checks for Compound Design 2.0

These checks reproduce the eight failures observed on Windows 11 with an AMD Radeon 780M. Run from `apps/native` after [building the embedded web editor](./installation.md#running-in-development). Use a disposable library. A GPU that runs the effects is required. Leave `RUNE_ALLOW_NO_GPU` unset. A skipped hardware path does not count as a graphics pass.

## Run the regression cases

```sh
cargo test --locked -p compound-design-render --lib design_materials_apply_brightness_under_a_zero_blur_lens
cargo test --locked -p compound-design-render --test svg_parity -- pixels::letters::pictures_of_faces pixels::letters::right_to_left pixels::letters::some_filled_in_two_places --exact
cargo test --locked -p compound-design-shaders --lib -- tests::every_shader_draws tests::pictures_reach_every_shader_that_takes_one tests::grouped_readbacks_preserve_pixel_order_and_distinct_uniforms tests::faded_backs_and_the_room_around_a_picture_stay_see_through --exact
```

Expect one, three and four passing cases respectively. Set `COMPOUND_DESIGN_SAVE_SVG_PARITY=1` for the SVG command to retain matching canvas and file PNGs under `target/tmp/verified-*.png`. Failure diagnostics are saved independently. The comparison tolerances are unchanged.

| Area | What to verify |
| --- | --- |
| Glass | Red increases by more than 70 levels across the seam at half brightness and zero blur. The green foreground and the unfiltered background stay intact. |
| SVG | Right-to-left and multi-fill lettering line up with the canvas. Color glyphs keep their gradient. COLR v1 glyphs that use fixed colors can embed PNGs at the target resolution. Glyphs dependent on the text color retain the vector or text fallback. |
| Effects | Fluted Glass uses explicit derivatives for the textured blur. Halftone Dots checks cell parity before pixel offsets. All effects must render, accept their images, preserve transparency and agree between single and batched draws. |

## Check the entire candidate

Run `cargo test --locked --workspace --no-fail-fast -- --test-threads=4`. At the repository root, run `node tools/verify-identity.mjs --artifacts` to verify the embedded assets, workspace membership, active references and MCP schemas.

Once the workflow is on the default branch, a manual run of **CI** covers Windows, macOS and Linux, including the Linux pixel tests excluded from the automatic workflow. Review the results per platform and record which tests used a hardware or software GPU. This workflow has no release step. Validate installation, signatures, desktop rendering, import, export and the local MCP connection on each supported architecture before public distribution.
