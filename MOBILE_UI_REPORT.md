# Mobile UI report — responsive layer for the bundled webcli UI

Date: 2026-12-10 · Branch: `update-mobile-ui-2026-12-10` · Base: main @ `0c59188f`
Version: versionCode **5**, versionName **1.4-webcli-a9a6ce6-mobile**
(webcli itself unchanged at a9a6ce6 — this release is UI fit only.
WalletService re-extracts assets on versionCode change, so existing installs
get the new UI wholesale on first launch after updating.)

## Why
The bundled webcli UI was designed desktop-first, but this app's only real
surface is a phone WebView. Abdurahman: "Make the ui applicable for mobile ui
and make it responsive."

## Audit (BEFORE) — measured, Chromium headless at 360/390/768/1280
Method: local static server + Playwright; two passes — initial DOM per page,
and a populated-state probe on index.html (each real view activated, import
form revealed, realistic stealth table + storage rows injected as wallet.js
renders them). Raw data + screenshots: `mobile-ui-evidence/before/` in the
working clone (not committed).

Defects found:
1. **Stealth table page overflow on phones** — `.stealth-table` is nowrap,
   width:auto, no scroll container: scrollWidth **673 @360, 674 @390**.
2. **Dev view overflow @360** — scrollWidth 388: `.ide-bottom-tabs` nowrap
   flex with no scroll container; IDE keeps a 200px file tree beside the
   editor (~160px for code); 16/16 dev inputs at 11px.
3. **Nav tabs overflow at 701–900px** — nowrap + min-width:100px × 8 tabs =
   800px minimum: at 768 **every** index view measured scrollWidth **832**.
4. **Inputs < 16px everywhere** (auto-zoom on focus, hard to read): base
   11px, and style.css's own ≤700 media query keeps form inputs at 11px.
   Visible sub-16px inputs: send 4/4, encrypt 4/4, settings 7/7, dev 16/16,
   import 1/1, circles 2/2, bridge/swap amount inputs 14px. (PIN inputs were
   already 16px.)
5. **Touch targets < 44px**: at 360 essentially every visible button/tab —
   min height 17px (settings), 26px typical (nav tabs ~26px, action-btn
   ~31px, load-more ~29px, token-btn ~23px, ide-btn 22–26px, bridge
   connect-btn ~25px, max-btn ~20px).
6. **Viewport/safe-area**: all 5 pages had width=device-width but none had
   viewport-fit=cover; zero `env(safe-area-inset-*)` anywhere — notch and
   gesture-bar insets unhandled.
7. **Modals**: `#modal-box` min-width:300px, no max-height/internal scroll;
   generic `.modal-box` min-width:300px; circles browser overlay inset:16px
   wastes phone screen.
8. **Header ≤700**: subtitle shrinks to 9px; status pill + network picker +
   logout crowd one row.
9. **Storage rows**: `.storage-key` min-width:200px eats 55% of a 360px row.
10. **Circles**: preview body min-height:640px forces a tall empty block.
11. **`.ui-gallery-grid`** minmax(320px,1fr) could overflow <320px containers.

Already fine upstream (kept untouched): desktop-table→card-list swap ≤700,
form-split stacking, cipher.css breakpoints, bridge/swap ≤500 full-bleed,
circles grid stacking ≤980, network-result full-width ≤700.

## Approach — a separated mobile layer (sync-friendly)
- **One added stylesheet**: `app/src/main/assets/static/mobile.css`, linked
  LAST in `<head>` on the 5 HTML pages (after upstream style.css, cipher.css
  and page-inline styles). All rules gated behind max-width media queries —
  desktop >900px is untouched.
- **Canonical source + re-apply tooling** at repo root: `mobile-ui/mobile.css`
  and `mobile-ui/apply_mobile_ui.py` (idempotent: copies the CSS, adds
  viewport-fit=cover, inserts the link). `cross_compile.sh` now re-runs it
  after its static/ full sync, so future webcli syncs keep the layer.
- **Upstream deviation is exactly**: mobile.css (new) + 2 lines in each of
  the 5 HTML files (viewport-fit=cover in the meta, one stylesheet link).
  Verified with `diff` against webcli a9a6ce6 static/ — nothing else differs.
- No redesign, no rebrand: upstream colours/typography preserved; the layer
  only fixes fit, targets, input size, contained scrolling, safe areas.

What mobile.css does:
- ≤900px: inputs/textareas/selects at **16px** (code-editor textareas are
  the one documented exception — their syntax-highlight overlay is laid out
  at 11px and would misalign), text inputs ≥44px tall, checkboxes 22px;
  **all buttons/tabs/summaries ≥44px** targets; modals fit the viewport
  (min-width:0, max-height 100dvh−32px, internal scroll, safe-area padding).
- 701–900px: nav tabs flex to fit (min-width:0, ≥44px tall) — kills the
  832px overflow band.
- ≤700px: page never scrolls sideways (overflow-x: clip + contained
  scrollers); nav wraps 4-per-row at 44px; `.stealth-table` scrolls inside
  its own box; storage rows stack; IDE tree stacks above the editor;
  bottom-tab strip scrolls internally; header wraps with safe-area top
  padding and a 10px subtitle floor; network menu/result go near-full-width;
  circles overlay goes full-screen and its preview shrinks to 55dvh;
  footer gets safe-area bottom padding; wrap goes full-width.
- ≤480px: stat boxes go 2-per-row; mnemonic grid auto-fits ≥100px cells.

## Verification (AFTER) — same harness, `mobile-ui-evidence/after/`
Horizontal overflow (scrollWidth vs clientWidth):
- Pages (initial DOM), 360/390/768/1280: **no overflow anywhere** (index@768
  was 832 → 768).
- Index views (populated probe), all 11 states × 4 widths: **no overflow
  anywhere** (stealth 673→360 @360, 674→390 @390; dev 388→360 @360).
Inputs <16px (visible): **0 on every page/view at 360/390/768**, except the
4 code-editor textareas in the dev view (documented exception above).
Touch targets <44px (buttons/tabs/summaries): **0 at 360/390/768 on every
index view** (minimum target height 26→**44**, settings 17→**44**). Remaining
sub-44 elements are inline TEXT links inside paragraphs (bridge "refresh
status"/explorer links, 2 cipher links) — not controls; left as upstream.
Desktop regression check @1280: per-page and per-view metrics **identical
before/after** (all rules are ≤900px), and the 1280 screenshot is visually
unchanged. Before/after screenshots for all pages at all 4 widths are in
`mobile-ui-evidence/{before,after}/`.

## Files changed
- `app/src/main/assets/static/mobile.css` (new)
- `app/src/main/assets/static/{index,circles,cipher,bridge,swap}.html`
  (viewport-fit=cover + mobile.css link — 2 lines each)
- `mobile-ui/mobile.css` (new, canonical source), `mobile-ui/apply_mobile_ui.py` (new)
- `cross_compile.sh` (re-apply mobile layer after static sync)
- `app/build.gradle` (versionCode 4→5, versionName 1.4-webcli-a9a6ce6-mobile)
- `.github/workflows/build-apk.yml` (push trigger += this branch, same as
  the 2026-12-09 branch did)
- `MOBILE_UI_REPORT.md` (this file)

## CI
Branch push triggers build-apk (no [skip ci] — CI is the build path).
Run: _filled in after the run completes._

## Next step (Abdurahman's call)
Merge `update-mobile-ui-2026-12-10` to main, then cut release
v1.4-webcli-a9a6ce6-mobile with the APK from the green run — same flow as
v1.3. The PVAC device smoke-test recommendation from the v1.3 notes still
stands before promoting any APK widely (the native binary is unchanged in
this update, so the risk profile is v1.3's, not new).
