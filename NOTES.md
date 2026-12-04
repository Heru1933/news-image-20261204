# Build notes — news-image-20261204

Entry: "Kim heads home, India hikes rates, and Paris targets the shadow fleet — the world on Friday 4 December 2026". Built from scratch from SPEC-VARIANT.md (layout/geometry/helpers) plus the coordinator brief (all story texts verbatim). `tools/render.py` is standalone (PIL only); `main.py` only copies `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`.

## Illustration key (11 new scenes, one per card)

- Top 1 `kim`: dawn train crossing a bridge under a yellow sun, "40 YEARS" and "FIRST STATE VISIT TO CHINA".
- Top 2 `rbi`: rate dial with the needle at 6%, "6%" big, "+50 BP" with a red up-arrow, "REPO RATE", dial ends labelled "5.5%" and "6%".
- Top 3 `fleet`: black tanker hull with bridge and funnel, "670" and "VESSELS BLACKLISTED", a grid of 40 red dots (one per nation) labelled "40 NATIONS".
- Med 1 `bolton`: courthouse with pediment and columns, "SENTENCING", yellow gavel and sound block.
- Med 2 `woolworths`: cream price tag reading "PRICES DROPPED" struck through in red, "266" and "PRODUCTS".
- Med 3 `duterte`: witness figure at the stand with a microphone, "WITNESS 2" and "SECOND WITNESS".
- Med 4 `spacex`: two Falcon 9 rockets with flames, "FLORIDA", "CALIFORNIA", "×2".
- Med 5 `paraguay`: bank building with pediment and columns, "REFUNDS" and "ROUND 2", a stack of three gold coins.
- Med 6 `sara`: scales of justice, "817.87M" and "PESOS".
- Med 7 `kyiv`: a single candle with a yellow flame before a dark skyline, "DAY OF MOURNING".
- Med 8 `gukesh`: 4×4 chessboard with a white king and a black piece, "2.5–4.5", "GAME 8", "WHITE TO MOVE".

## Results

- `entry.png`: 1024x1024, 567,520 bytes (< 1 MiB).
- sha256: `c019212f1cd8968ca4183e50e890cfb56f9df23d23eef1280cab9db7491fc842`
- Final y: 1012.52 (limit 1014).
- Determinism: `render.py` run twice → identical sha256 (both runs `c019212f…`). `main.py` run twice to different output dirs → original and both copies byte-identical (sha256 `c019212f…` all three).
- `check_boxes()`: 166 boxes, zero overlapping text-box pairs.

## Deviations from the v6 spec (forced, all documented in render.py)

1. **Medium summaries need 3 lines, not 2.** Seven of the eight verbatim medium summaries are 100–118 characters; at the 10px minimum in a 215px column they wrap to 3 lines (measured with the real Arial metrics). The `fit_lines()` max for medium summaries is 2 lines first (11px down to 10px), then a 3rd line at 10px. The 10px minimum was NOT lowered and no text was cut. The spec's own card height formula already uses the real line count. (Same deviation as the 20261203 build.)
2. **Medium headline 2 needs 3 lines, not 2.** "Woolworths misled shoppers with fake discounts" does not fit 2 lines even at the 15px minimum: "Woolworths misled shoppers" alone measures 226.0px at 15px Georgia Bold, wider than the 215px column. Same treatment as (1): 3 lines at 15px, no text cut, no size below the minimum.
3. **Whitespace tightened by 38px total** so the longer verbatim texts still end at y ≤ 1014: header gaps 6→4 / 8→6 / 8→6, stat-strip gap 6→4, stat rule gap 6→4, top-card trailing padding 6→4, gap after top-3 8→4, medium-card trailing padding 8→4 (×2 rows), medium inter-row gap 8→4, map rule gaps 6→4 / 8→6, gap after map/Also 7→4, date-check rule gap 6→4 and gap to sources 2→1. No text, font size, card width, banner height or wording changed. Without this, final y was 1050.52.
4. **text_block registers boxes with explicit shared boundaries** (`y1 = y + (i+1)*step`) instead of accumulating `y0 + lh` per line: float rounding made two touching line boxes overlap by ~1 ULP and trip `check_boxes()`. Same drawing positions, same box sizes; only the boundary arithmetic changed.

## QA findings (visual, full view + crops per section)

- No overlapping or clipped text anywhere; all 11 illustrations distinct and inside their boxes; map pins + legend readable (all 10 pins legible, Europe cluster 3/6/10 distinct); Date Check exactly 2 lines; Sources exactly 1 line.
- Medium headline 2 wraps to 3 lines at 15px as designed; the Woolworths card stays within its box.
- Weakest illustration: **kim** — the train reads as a flat white bar with a red stripe at full-page scale; the wheels are nearly invisible and the scene carries less detail than the dial, the tanker, or the scales. Second-weakest: the **bolton** gavel, which reads as a small yellow wedge until you look closely.
- Minor: the fleet dots grid reads as a red dotted block at small size (the count of 40 is only verifiable up close); the Kyiv candle flame is small next to the "DAY OF MOURNING" caption.
- Kit check (`node <kit>/cli/makefun.mjs check --kit <kit> --repo <repo> --worktree`): **4 passed, 1 failed, 14 skipped, 5 checked at submission**. Passed: competition_open, snapshot (5 files, 600,548 bytes), license_osi (MIT), entrypoint (main.py, python3.13). Failed: transcripts_present only — expected before bundling; the coordinator bundles transcripts at submit time. The 5 at-submission checks (repo_public, repo_owner, repo_created_after_open, commit_in_repo, duplicate_snapshot) need the GitHub repo the coordinator creates.
- `main.py` test: run twice to /tmp/out1 and /tmp/out2 — original and both copies byte-identical, sha256 `c019212f…` (all three).
- No .ttf/.otf files anywhere under repo/ (find returns 0); fonts live only in the build dir `../fonts/`, outside the repo.
