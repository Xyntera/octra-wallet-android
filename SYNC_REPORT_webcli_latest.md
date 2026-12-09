# Webcli Sync Report — 2026-12-09

## Which repos exist (verified via GitHub API, PAT helper)
- `octra-labs/webcli` — EXISTS. Default branch `main`. Latest commit **a9a6ce67a5818fa6913fa0039b9dd62f3aeac4f4**, 2026-11-19 01:17 UTC, "Speed up private proofs, fix claims and retry busy RPC". Pushed 2026-11-19.
- `Xyntera/octra-wallet-android` — **EXISTS and is a real, distinct repo** (not a fork/mirror/rename of the Flutter wallet). Description: "Full Android wrapper for octra-labs/webcli. Zero feature loss." JavaScript/Java, created 2026-04-02, last push 2026-04-25, main head `92707c2bdb91`, plus a stale branch `update-webcli-2026-04-23` (`7ef4c28167bb`). Architecture: `cross_compile.sh` cross-compiles the webcli C++ server for Android ARM64, bundles binary + `static/` web UI as APK assets, WebView on port 8420.
- `Xyntera/Octra-Wallet` — EXISTS, the Flutter wallet (pubspec `ouqro_wallet`, local copy `~/workspace/octra-work` at 1.5.0-beta.4+17). Remote `beta` head verified: `c07c4a0604ee` (W2-2/W2-5 fixes, [skip ci]) — unchanged by this task.

## Upstream commits consumed
- **Since the Flutter wallet's last synced baseline a9a6ce6: 0 commits.** `git fetch origin` in `~/workspace/webcli-upstream` (tagged `baseline-a9a6ce6`) shows HEAD == origin/main == a9a6ce6. There is nothing newer on webcli main to port into the Flutter wallet.
- Open (unmerged) webcli PRs were NOT consumed — they are not "latest webcli": #30 (httponly cookies), #28 (circle/PIN prompt wording), #25 (Termux), #24 (bridge claim/RPC), #22, #20, #18, #17, #13, #8, #7, #5, #3, #2. Flagging #24/#13/#30 as worth watching if they merge.
- **Since the Android wrapper's last sync (~2026-04-23, webcli `1fc3302`): 24 commits** to a9a6ce6, 181 files changed, +48,136/−4,632. Full list: a9a6ce6, 2820850 (PR #27 merge), 7679127, 9912baf, cfe9d91, 4115926, 5eb8088, 7bd7c89, 52fca46, 549536d, 8059a1b, b4ae091, 10f2977, 6c090cc, 26880d5, 0a104b7, d1e4589, c743b0b, 8182d97, a667311, 27748c8, f9c73e1, 0c1303c, fc8a857.

## Categorized upstream changes (1fc3302..a9a6ce6, relevant to the Android wrapper)
- **Crypto/PVAC (BREAKING-sensitive):** pvac security update + circle policies (10f2977), PVAC improvements (b4ae091), reject noncanonical ristretto encodings (6c090cc), `pvac/include/pvac/crypto/keygen.hpp` changed (~165 lines in the cumulative diff), plus new headers: pvac_migration, pvac_upgrade_policy, pvac_bridge, pvac_map, stealth_claim/scan. ⚠️ This is the same Jul–Aug 2026 PVAC change-set that previously broke mainnet keygen for the Flutter wallet (dual-profile fix). For the Android wrapper it ships as upstream's own binary, so it inherits upstream behaviour exactly — but the rebuilt binary MUST be tested against mainnet before release (see Blockers).
- **RPC/network:** network switching + protect pending claims (7bd7c89, PR #27), retry temporary failures reading network identity (7679127), retry busy RPC / rpc_retry.hpp, rpc_gate/rpc_io/rpc_scope/rpc_state, endpoint_policy.hpp, bridge fix (d1e4589), rpc fix (8182d97).
- **Wallet flows:** claim recovery fixes (cfe9d91, a9a6ce6), bridge history/recovery/lost-tx search (0c1303c/fc8a857), program commands + program_cli_* / program_rpc_* / program_terminal (52fca46 — entirely new lib/*.cpp units), circles UI + circle_bridge_policy, cipher pages, swap updates, PIN requirements (549536d/8059a1b), pin_guard.hpp, api_access.hpp, tx_journal.hpp.
- **UI/static:** wallet.js +3,441 lines cumulative, new files: amount_units.js, api_access.js, bridge.html/js, cipher.*, circles.html/js, circle_*.js, pin.js; style.css, index.html, templates (amm/escrow/multisig/token/vault) updated.
- **Fees/address/key handling:** no standalone fee-table commit in this range; amount handling consolidated in amount_units.js; key handling changes are inside the PVAC items above.

## Audit — Flutter wallet (~/workspace/octra-work) vs a9a6ce6
Status: **already present, nothing to port.** Spot-verified in code:
- Busy-RPC retry: `lib/rpc.dart:180-197` explicitly implements upstream Nov 2026 rpc_retry behaviour (retry transport/5xx reads, never auto-retry submissions).
- Network switching + per-network pending claims: `lib/wallet.dart` network profiles, `_pendingClaimsKey` per wallet+network, claim load/save/recovery (lines 244-247, 3080-3488).
- Dual-profile PVAC (legacy mainnet / extended devnet) intact in `lib/wallet.dart:162-165` and native core — untouched, as instructed.
- Remote beta head still c07c4a06; no new commit made (no changes were needed).

## Changes made — Android wrapper (~/workspace/octra-android-clone, a fresh tarball clone of Xyntera/octra-wallet-android@main)
1. **`app/src/main/assets/static/` — fully replaced** with webcli a9a6ce6 `static/` (rsync --delete). Verified `diff -rq` = identical, 35 files. This brings in circles, cipher, bridge pages, pin.js, amount_units.js, api_access.js, updated wallet.js/templates/icons.
2. **`cross_compile.sh` — build fix (diverged, would have failed):** upstream split program logic out of main.cpp into 11 `lib/*.cpp` units (per upstream Makefile `PROGRAM_SOURCES`). The old script linked main.cpp alone. Script now compiles/links those 11 sources + `-pthread`, and its static-copy step no longer nests `static/static` on re-runs.
3. **`app/build.gradle`:** versionCode 3 → 4, versionName "1.2" → "1.3-webcli-a9a6ce6" (WalletService re-extracts assets on versionCode change, so existing installs will pick up the new UI).

## NOT done / blockers
- **Native binary NOT rebuilt:** `app/src/main/assets/octra_wallet_arm64` and `jniLibs/liboctra_wallet.so` in the clone are still the April 2026 build. Rebuilding requires Android NDK r26+ + SDK build-tools 34 + Java/Gradle — **none are installed in this VM** (no flutter/dart/java/NDK found). The updated `cross_compile.sh` is ready to run on a machine with the NDK: `NDK_PATH=... WEBCLI_DIR=~/workspace/webcli-upstream ./cross_compile.sh`, then `./gradlew assembleRelease`.
- **⚠️ PVAC keygen caution:** because the Apr→Nov range includes the PVAC security/keygen changes, the rebuilt binary must be smoke-tested for wallet restore + mainnet PVAC registration before any APK is published. Do not ship a rebuilt APK on static-assets verification alone.
- **Nothing pushed.** The existing gh_api.py helper is hard-scoped to Xyntera/Octra-Wallet; no push was attempted to octra-wallet-android. The complete updated tree is at `~/workspace/octra-android-clone/` (changed files: all of `app/src/main/assets/static/**`, `cross_compile.sh`, `app/build.gradle`, plus this report). No GitHub Actions triggered, nothing released.

## Verification results (exact)
- webcli fetch/log: 0 commits after a9a6ce6 on main — PASS (checked via git and GitHub API).
- Static sync: `diff -rq` android assets vs webcli a9a6ce6 static — IDENTICAL.
- `bash -n cross_compile.sh` — OK.
- Latest webcli PVAC host compile: `g++ -std=c++17 -march=native -c pvac/pvac_c_api.cpp` — PASS (955K object; without `-march=native` it correctly errors demanding AES hardware flags, matching upstream Makefile).
- Program sources syntax check (`lib/program_rpc.cpp`, `lib/limited_file.cpp`, -fsyntax-only) — PASS.
- Flutter analyze/test: **NOT RUN — Flutter SDK is not installed in this VM.** No Flutter code was changed, so no regression was introduced by this task, but analyze was not re-verified.
- Full webcli host build: not attempted to completion — LevelDB dev headers missing in VM (`/usr/include/leveldb/db.h` absent); OpenSSL headers present.

## Next step needing Abdurahman's approval
1. Approve pushing the static+build-script update to `Xyntera/octra-wallet-android` (new branch, [skip ci] convention does not apply there — its workflow is `build-apk.yml`; confirm whether to push to main or a branch).
2. Decide where the ARM64 binary rebuild happens (install NDK r26 in this VM, or build on his PC), followed by a mainnet PVAC smoke test before any APK release.

---

# Addendum 2026-12-09 (evening) — built and pushed in the repo's own format

At Abdurahman's direction ("learn how it builded, use same format"), the update was redone following the repo's own build format, learned from evidence:

## Build format learned (evidence)
- **Main's workflow is the OLD format**: `.github/workflows/build-apk.yml` on main only runs `./gradlew assembleRelease` (JDK 17 temurin, keystore from secrets) — it does NOT build the native binary. On main, the binary is committed prebuilt in TWO identical copies: `app/src/main/assets/octra_wallet_arm64` and `app/src/main/jniLibs/arm64-v8a/liboctra_wallet.so` (md5-identical, verified). The runtime copy is the jniLibs one — `WalletService` runs `nativeLibraryDir/liboctra_wallet.so`.
- **The repo's newer format lives on branch `update-webcli-2026-04-23`** (never merged): prior webcli updates were prepared on a branch named `update-webcli-<date>` with `sync:`/`fix:` commit messages, straight from main's head. Its workflow has TWO jobs: (1) `cross-compile-native` — downloads **Android NDK r26d**, checks out `octra-labs/webcli@main` into `webcli-src`, runs `./cross_compile.sh` with `WEBCLI_DIR`+`NDK_PATH`, uploads the binary as artifact `octra-wallet-arm64-binary` (7d); (2) `build-apk` — downloads that binary into assets, JDK 17 + Android SDK, keystore secret with debug fallback, `./gradlew assembleRelease`, uploads artifact `octra-wallet-apk` (30d). Its push triggers include the update branch itself. **Its last two runs succeeded** (24926768582, 24926768775, 2026-04-25).
- **Branch `cross_compile.sh` format**: API **28** (getrandom() needs it; `-D__ANDROID_API__=28`), auto-clones webcli when `WEBCLI_DIR` is unset, OpenSSL 3.3.0 + LevelDB 1.23 cross-built, `-march=armv8-a+crypto`, `-static-libstdc++`. Branch `app/build.gradle`: minSdk **28**, debug buildType added.
- **One branch-format bug at a9a6ce6**: its script links `main.cpp` alone — upstream has since split 11 `lib/*.cpp` program units (upstream Makefile `PROGRAM_SOURCES`, verified identical list). The merged script keeps the branch format and adds those 11 units + `-pthread`, plus a full `static/` sync (with stale-file cleanup) instead of the branch's selective copy, because this update tracks latest webcli wholesale.

## What was built here
- Installed the workflow's exact toolchain in `~/workspace/toolchains/`: Android NDK **r26d** (from dl.google.com, same URL as the workflow).
- Ran the repo's own path: `NDK_PATH=~/workspace/toolchains/android-ndk-r26d WEBCLI_DIR=~/workspace/webcli-upstream ./cross_compile.sh` — **exit 0**. OpenSSL + LevelDB cross-built, PVAC compiled, binary linked. Log: only `__ANDROID_API__` macro-redefinition warnings (inherent to the branch script's flags), zero errors.
- **Fresh binary**: `octra_wallet_arm64`, 16 MB (April build: 12 MB), ELF 64-bit ARM aarch64 PIE, interpreter `/system/bin/linker64`, sha256 `32263efefc03d7ef11af7975844e00f42551edef4b742ba32a4e72bd48ce46e7`, md5 `290edfbc4ac5fc2b58f1270109780640`. Copied identically to `jniLibs/arm64-v8a/liboctra_wallet.so` (main's two-copy shape). Strings confirm new-era code inside: `/api/circle/*` endpoints, `key_switch` fee logic.
- **Source provenance (PVAC gate)**: built from `~/workspace/webcli-upstream` at HEAD `a9a6ce67a5818fa6913fa0039b9dd62f3aeac4f4` (clean tree, tag `baseline-a9a6ce6`); sorted-tree sha256 of sources `df93b7873b276a27905a1e5c26305ed6702884be568d0012a752d2df00a1bedd`. `static/` in the APK assets verified byte-identical to a9a6ce6 (`diff -rq`).
- Version: versionCode 4, versionName `1.3-webcli-a9a6ce6`, minSdk 28 (branch gradle format).

## Push
- Branch **`update-webcli-2026-12-09`** created from main head `92707c2bdb91` (repo convention), ONE commit in the branch's style containing: merged `cross_compile.sh`, two-job `build-apk.yml` (push triggers updated to this branch), branch-format `app/build.gradle` + version bump, full a9a6ce6 `static/` (24 changed + 14 new files), fresh binary in both locations, and this report. No `[skip ci]` — CI is the build path.
- Commit: PUSH_SHA_PLACEHOLDER
- Workflow run: RUN_PLACEHOLDER

## Remaining gates
- ⚠️ **PVAC device smoke test (mandatory before distributing any APK)**: the Apr→Nov range includes the PVAC/keygen change-set that broke mainnet keygen for the Flutter wallet. This binary is upstream's own code built upstream's own way, but it MUST be smoke-tested on a real device — wallet restore + mainnet PVAC registration — before the APK is shared with anyone. The CI artifact is a build artifact, not a release.
- The branch is not merged to main; merging remains Abdurahman's call after the smoke test.
