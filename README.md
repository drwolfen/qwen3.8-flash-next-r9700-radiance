# qwen3.8-flash-next-r9700-radiance

[![Release](https://img.shields.io/badge/release-r9700--v3.1.0-brightgreen.svg)](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/releases/tag/r9700-v3.1.0)
[![Verified GPU](https://img.shields.io/badge/verified%20GPU-r9700--v3.1.0-brightgreen.svg)](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/releases/tag/r9700-v3.1.0)
[![HuggingFace RAD2](https://img.shields.io/badge/HuggingFace-IQR--V4%20RAD2-yellow.svg)](https://huggingface.co/StillDeadcode/qwen3.8-next-flash-uncensored-iqr-v4)
[![Source Model](https://img.shields.io/badge/Base-orcarouter%20Uncensored-orange.svg)](https://huggingface.co/orcarouter/Qwen3.8-Flash-Next-Uncensored)
[![Docker](https://img.shields.io/badge/ghcr.io-qwen3.8--flash--next--r9700--radiance:v3.1.0-blue.svg)](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/pkgs/container/qwen3.8-flash-next-r9700-radiance)
[![License](https://img.shields.io/badge/engine%20license-Apache--2.0-lightgrey.svg)](LICENSE)

> [!IMPORTANT]
> **`r9700-v3.1.0` / `v3.1.0` (Branch `feat/v3.1.0-ling33-backports`, code [`f606d246`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/f606d246) — Track-4 Dual-R9700 GPU Verified):**
> - **Cross-Engine Backports ([`f606d246`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/f606d246)):** Proportional thinking budget `effective_thinking_budget()` (`RADIANCE_THINK_MAX_FRAC=0.75`), `RADIANCE_DRY_RESET_ON_THINK_CLOSE=1`, `RADIANCE_THINK_SOFT_CLOSE_FRAC=0.65`, `RADIANCE_THINK_HESITATION_MAX_NGRAM_REPEAT=3`, `RADIANCE_THINK_HESITATION_MIN_TOK=384`, `think_freeze`/`dry_floor` FFI and draft-walk enforcement, `!staging_` guard on `Ctx::ct_on()`, worker launch barrier (`std::atomic<bool> go`) + `64 MiB` `MADV_POPULATE_WRITE` chunking in `prefault()`, `allow_trigger` lazy grammar deferral inside `<think>`, `GbnfProgram::kMaxMasks=4096`, bounded `O(1)` `SchemaCache` LRU (`256` entries / `64 MiB`), `RADIANCE_MEDIA_DECODE_CACHE=1` `DecodeCache` (`32` entries / `64 MiB` / `8 MiB` raw cap), `YUVJ*→YUV*` `swscaler` normalization, and `RAD_HAVE_VISION_DIGEST=1` SHA-256 `VisionCache` (`128` max entries, generalized for untyped single-segment image towers).
> - **Offline & Host Test Gates (`f606d246`):** **`222/222` Rust tests**, **`vision_cache_test` `8/8`**, **`sample_test` `135/135`**, **`server_test` `221/221`**, **`gbnf_test` `34/34`**, and **`hostbench_test_perf` `1/1` (`2.15 s`)**.
> - **Docker Context ([`4401fdc6`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/4401fdc6)):** `.dockerignore` excludes `target`, `docs`, `charts`, `assets`, and chart scripts from the build context.
> - **Track-4 Live Dual-R9700 GPU Verified (`v3.1.0`):** Boot `39.1 s` (`30.71 GiB`/card, `48,640` pcache entries / `194,560` tok loaded in `5.7 s`, `7.58 GiB` KV = `1,048,604` tok), `c=1` median **`191.10 tok/s`** (`0.039–0.043 s` TTFT, `bench_track4.py` 256t SSE), `c=2` agg **`300.90 tok/s` (`320.83 tok/s` sum stream)**, `30.1K` cold prefill **`4,638.0 tok/s`** (`6.494 s` cold, **`0.415 s` warm** / `28,672` cached, needle PASS), Vision `0.299 / 0.287 s` (`I vision cache reused 2 image(s), 3344104 bytes retained`, **`0` `swscaler`**), `THINK_MAX_FRAC=0.75` (`193/256` tok, `291` content chars), and `KFD=0`.

> [!NOTE]
> **Verified GPU Baseline `r9700-v3.0.0` (`v3.0.0`, `512K` YaRN-2x, `i8` KV, `exact` + DRY):** `200K / seqs=8` decode **`c1`: `236.94 tok/s`** · **`c4`: `459.75 tok/s` agg** (`114.94 tok/s` per stream) · `cardclock`: **`215.9 tok/s`** (`10.81 ms/step`, `0.498` MTP accept, `3101/3105 MHz` @ `235 W`), cold prefill `4K / 16K / 64K` **`3,636.3 / 4,122.0 / 4,178.9 tok/s`**. Live `512K YaRN-2x / seqs=2` multi-turn (`132K–138K` ctx): **`197.1–265.8 tok/s` decode · `1.26–1.92 s` TTFT** (`131K–135K` prefix-cache hit, **`95.81 s`** cold load, `0` warnings/errors).

Custom fork of [StillDeadcode/radiance](https://codeberg.org/StillDeadcode/radiance) (`v2.6.0`) tuned for **Qwen3.8-Flash-Next Uncensored (`IQR-V4`)** ([`StillDeadcode/qwen3.8-next-flash-uncensored-iqr-v4`](https://huggingface.co/StillDeadcode/qwen3.8-next-flash-uncensored-iqr-v4), abliterated [`orcarouter/Qwen3.8-Flash-Next-Uncensored`](https://huggingface.co/orcarouter/Qwen3.8-Flash-Next-Uncensored)) on **dual AMD Radeon AI PRO R9700 (`gfx1201`, 64 GiB VRAM)** + **dual Intel Xeon Platinum 8160** AVX-512 hosts over PCIe 3.0 x16, with **host CPU & CLI tool subsystems rewritten in Rust (`crates/`, 14 domain crates + `rad-ffi`: `90,925` LOC / `2.94 MB` = `25.5%` of authored host bytes / `34.0%` of host LOC)** while keeping RDNA4 HIP device kernels tuned for `gfx1201` (`libr4d.so`).

- **Pre-built model weights (Hugging Face):** [`StillDeadcode/qwen3.8-next-flash-uncensored-iqr-v4`](https://huggingface.co/StillDeadcode/qwen3.8-next-flash-uncensored-iqr-v4) ([`qwen3.8-next-flash-uncensored-iqr-v4.rad`](https://huggingface.co/StillDeadcode/qwen3.8-next-flash-uncensored-iqr-v4/resolve/main/qwen3.8-next-flash-uncensored-iqr-v4.rad), `113.32 GiB` `RAD2`, `48` layers, `512` experts top-10 + `1` shared, protected BF16 outliers, native MTP-3 + vision tower, `262,144` trained context extended to **`524,288` (`512K`)** at load time via `rope-scaling: yarn:2`)
- **Docker Registry (GHCR):** [`ghcr.io/drwolfen/qwen3.8-flash-next-r9700-radiance`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/pkgs/container/qwen3.8-flash-next-r9700-radiance) — image tags: `:v3.1.0` (`:latest`, Track-4 verified) · `:v3.0.0`
- **Git / Release Tags:** [`r9700-v3.1.0`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/releases/tag/r9700-v3.1.0) (Latest Verified GPU) · [`r9700-v3.0.0`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/releases/tag/r9700-v3.0.0)
- **Production config & systemd unit:** [`deploy/qwen38-radiance/radiance.yaml`](deploy/qwen38-radiance/radiance.yaml) · [`deploy/qwen38-radiance/qwen38-radiance.service`](deploy/qwen38-radiance/qwen38-radiance.service)
- **Quantization recipe:** [`data/recipes/qwen4exp-iqr-v4.recipe`](data/recipes/qwen4exp-iqr-v4.recipe)
- **Release changelog & audits:** [`CHANGELOG.md`](CHANGELOG.md) · [`docs/LEGACY_REPOS_AUDIT.md`](docs/LEGACY_REPOS_AUDIT.md) · [`docs/AFFINITY_PORT_AUDIT.md`](docs/AFFINITY_PORT_AUDIT.md) · [`docs/PEER_ENGINES_AUDIT.md`](docs/PEER_ENGINES_AUDIT.md)

---

## Performance & Memory Charts (`r9700-v3.0.0` & `r9700-v3.1.0` Track-4 Verified)

> Chart generator: [`scripts/gen_qwen38_charts.py`](scripts/gen_qwen38_charts.py). Throughput (`tok/s`) is **higher is better (`↑`)**; latency (`TTFT s`) is **lower is better (`↓`)**. Includes verified **`v3.1.0`** Track-4 Dual-R9700 GPU measurements (`c=1` `191.1`, `c=2` `300.9` agg / `320.8` sum, `30.1K` prefill `4,638.0` / `0.415 s` warm, `VisionCache 3.34 MB`).

![Qwen3.8-Flash-Next IQR-V4 Decode Throughput (Dual R9700 gfx1201)](docs/charts/decode_progression.svg)

![Cold Prefill Scaling (v3.0 & v3.1 Track-4) & Warm 512K Prefix-Cache TTFT](docs/charts/prefill_512k_scaling.svg)

![Qwen3.8-Flash-Next 512K Memory Placement Budget (113.32 GiB RAD2 IQR-V4)](docs/charts/vram_host_budget_512k.svg)

### Verified Benchmarks & Live Telemetry (Dual R9700 `gfx1201`, 235 W cap)

> `v3.1.0` (`f606d246`) offline gates + Track-4 Dual-R9700 GPU verification passed (`39.1 s` boot, `c=1 191.1` / `c=2 300.9` [`320.8 sum`], `30.1K pf 4,638.0` / `0.415 s` warm, `VisionCache 3.34 MB`, `0` `swscaler`, `KFD=0`).

| Configuration & Workload | Measured Performance | Notes |
|---|---|---|
| **`v3.1.0` Track-4 (`512K` YaRN-2x, `i8` KV, `exact`, `bench_track4.py`)** | **`c=1`: `191.10 tok/s` · `c=2`: `300.90 tok/s` agg (`320.83 sum`)** | `39.1 s` boot (`30.71 GiB`/card, `6.59 GiB` pcache loaded in `5.7 s`); **`30.1K` pp `4,638.0 tok/s` (`0.415 s` warm, needle OK)**; Vision `0.30/0.29 s` (`3.34 MB` reused, `0` `swscaler`); `THINK_MAX_FRAC=0.75` (`193/256`); `KFD=0` |
| **`v3.0.0` 200K / `max-num-seqs: 8` (`i8` KV, `exact`, `f32` state)** | **`c1`: `236.94 tok/s` · `c4`: `459.75 tok/s` agg** (`114.94 tok/s`/stream) | `cardclock`: `215.9 tok/s` eng (`10.81 ms/step`, `0.498` MTP accept, `3101/3105 MHz` @ `235 W`) |
| **`v3.0.0` 200K / `seqs=8` Cold Prefill (`4K / 16K / 64K`)** | **`3,636.3 / 4,122.0 / 4,178.9 tok/s`** | Exact TP all-reduce wire |
| **`v3.0.0` 512K YaRN-2x / `max-num-seqs: 2` Live Multi-Turn (`132K–138K` ctx)** | **`197.1–265.8 tok/s` decode · `1.26–1.92 s` TTFT** (`95.81 s` cold load) | Production Hermes agentic tool + vision sessions (`131K–135K` prefix-cache hit, `0` warnings/errors) |
| **Verification Gates (`v3.1.0`, `f606d246`)** | **`222/222` Rust · `hostbench` `2.15 s` · `vision_cache` `8/8` · `sample` `135/135` · `server` `221/221` · `gbnf` `34/34` · `239/239` CPU CTests (`v3.0`)** | `0` ISA violations (`audit_cpu_isa.py --mode portable`), `8,644` ELF kernels (`0` spills), Track-4 GPU PASS |

---

## Rust Rewrite, `gfx1201` Kernels & Memory Placement (`512K` YaRN-2x)

### Rust Rewrite & `gfx1201` Kernel Optimizations (`v3.0.0` → `v3.1.0`)

- **Host & CLI Rust Rewrite (`crates/`, `90,925` LOC / `2.94 MB`):** 14 Rust domain crates + `rad-ffi` (`rad-core`, `rad-simd`, `rad-io`, `rad-format`, `rad-sample`, `rad-text`, `rad-kld`, `rad-place`, `rad-mem`, `rad-sched`, `rad-diag`, `rad-server`, `rad-mm`, `rad-tools`) with `0` dead `RAD_WITH_RUST` C++ fallbacks, zero-alloc NFC quick-check, bounds-free prefix chain hashing, Muła `VPSHUFB` base64 encoding, and bounded GBNF trie thread pools. Remaining device code in `libr4d`/`arch` stays C++20/HIP for `gfx1201` RDNA4 Wave32 execution.
- **`v3.1.0` (`f606d246`):** Extended `crates/rad-sample/src/{lib,sampler}.rs` with thinking safety parity (`rad_rust_sampler_dry_reset_on_think_close`, `rad_rust_sampler_think_freeze`, `rad_rust_sampler_think_soft_close_frac`, `rad_rust_sampler_is_think_boundary_piece`, `RADIANCE_THINK_HESITATION_MAX_NGRAM_REPEAT`, `RADIANCE_THINK_HESITATION_MIN_TOK`) and wired `DecodeCache`, `VisionCache`, `prefault()` barrier, and `O(1)` `SchemaCache` LRU.
- **`gfx1201` (RDNA4 / Infinity Cache / Wave32) Optimizations (`v3.0.0`):**
  1. **L2 / 64 MB Infinity Cache retention:** Locked `RADIANCE_MOE_NT_LOAD=0` & `RADIANCE_LOGITS_NT_LOAD=0` (`r4d_moe.hip`, `r4d_logits_gemm_i8.hip`), selective `RADIANCE_GDN_RU_NT_MB=16`, optimal `r4d_lm_row.h` stride, and cached `p[i]` prefetch in `r4d_prefetch.hip`.
  2. **Dead HC allocation elimination & `fmaf` accumulators:** Removed unused `.plain.q8`/`.plain.s8` buffers in `rad_block_hc.h`, `r4d_hc_bf16.hip`, and `halo_hc_read.hip`.
  3. **Wave32 coalesced RoPE/norm & attention:** `gen_lds_barrier()`, hoisted `inv_k`/`inv_v`, coalesced `uint32_t` stores in `gen_qk_norm_rope_gate.hip`, plus `ldg_u16`/`GPREV4` decode paths.
  4. **PLE zero-bounce `b_embd` & vectorized embed gather:** `embed_lookup_q_bf16` (`V=16`) and `RAD_BUF_PERSIST` on `b_ids_dev`/`b_embd` (`rad_block_ple.h`), paired with NUMA-0 2 MiB THP host staging (`RADIANCE_PLE_NUMA_THP=1`), bounded pre-futex AQL wakeup spin (`RADIANCE_HOST_WAIT_SPIN_US=150`), and KFD preflight (`RADIANCE_KFD_PREFLIGHT=1`).
  5. **Prefill MoE 64-row down-projection tile:** Enabled `dmt=4` 64-row tile for `i8a8h` (`r4d_moe.hip`).

### Dual R9700 (`gfx1201`) + Host RAM Memory Placement (`512K` YaRN-2x Profile)

Because Qwen3.8-Flash-Next's `113.32 GiB` container exceeds 64 GiB aggregate VRAM, [`deploy/qwen38-radiance/radiance.yaml`](deploy/qwen38-radiance/radiance.yaml) uses **`expert_tiered`** placement with **RAM-offloaded dense host tables** on NUMA Node 0:

| Tier / Subsystem | Live Footprint (`2 × 32 GiB` R9700 + Host RAM) | Details |
|---|---|---|
| **GPU Claimable / Elastic VRAM** | `28.35 GiB/card` (`25.99 GiB` elastic) | Total `vram_weights` rank 0: `20.77 GiB` (`20.14 GiB` VRAM tier, `47.68 GiB` mapped) |
| **VRAM Routed Experts (Elastic)** | `18.41 GiB/card` (`71%` base) + up to `7.36 GiB/card` lent | Hottest `IQR-V4` experts stay GPU-resident; cold misses read zero-copy (`host-pool-mib: 65536`) |
| **QSA Paged KV Cache (`i8`)** | `7.58 GiB/card` (`29%`) | **`1,048,604` KV tokens** = **`2.0` full `524,288`-token (`512K`) sessions** (`max-num-seqs: 2`, lends `7.36 GiB` idle) |
| **GDN Recurrent State (`f32`)** | `220.78 MiB/card` | Exact `f32` recurrent state (`state-cache-dtype: f32`) |
| **Host RAM Tiers** | `12.73 GiB` active pool (`1.43 GiB` fixed + `10.73–11.31 GiB` experts) | `embedding-placement: ram`, `vision-tower-placement: ram`, `ngram-placement: ram` (NUMA-0 2 MiB THP) |
| **Host RAM Prefix & Checkpoints** | `32.00 GiB` prefix cache + `7.05 GiB` checkpoints | `569,624` prefix entries (`2,278,496` tokens = `~4.35` full `512K` sessions) + `64` checkpoint slots (`112.73 MiB` each), persisted to `/models/pcache-qwen38.bin` |

> **Why `kv-cache-dtype: i8` (and not `fp8`) for Qwen3.8-Flash-Next:** Verified in `libr4d/r4d_rows.cpp`, `fp8` KV cache is only served for MLA models (e.g., GLM-5.3 / DeepSeek-V4.1). Qwen3.8-Flash-Next uses paged QSA (`attn_paged`, `head_dim=256`, `gqa=12`, `block_size=4`), which has GPU kernels exclusively for `bf16`, `i8`, `i6r`, and `i4r` — zero GPU `attn_paged` kernels exist for `fp8_e4m3`. Radiance's symmetric per-(token, head) `i8` (`7`-bit mantissa + `f16` scale) also provides higher precision than 3-bit-mantissa `fp8_e4m3`.

### Smartest, 512K Context & Anti-Repetition Configuration (`radiance.yaml`)

- **Bit-exact TP wire:** `tp: 2`, `tp-wire: exact` (removes lossy `wht6` quantization on prefill / large-batch all-reduces).
- **512K Context (`YaRN 2x`):** `rope-scaling: yarn:2` with `max-model-len: 524288` doubles the trained `262,144` RoPE span at runtime with no `.rad` reconversion needed.
- **High Thinking Budget & Tier:** `reasoning-effort-map: high=xhigh` (paired with client `reasoning_effort: xhigh`) + `thinking-token-budget: 24576`.
- **Tiered-Expert Concurrency (`max-num-seqs: 2`):** Matches the empirical [`radiance-vllm-qwen4exp`](docs/LEGACY_REPOS_AUDIT.md) finding — capping active sequences at `2` prevents concurrent decode batches from multiplying cold PCIe 3.0 expert misses while freeing VRAM for full `2 × 512K` `i8` KV slots and extra hot experts.
- **Anti-Loop Sampling Defaults:** `temp: 1.0`, `top-p: 0.95`, `top-k: 20`, `min-p: 0.01`, `presence-penalty: 0.35`, `repeat-last-n: 128`, `dry-multiplier: 0.5`, `dry-base: 1.75`, `dry-allowed-length: 4`, `dry-penalty-last-n: 2048`, `dry-sequence-breakers: ["\n",":","\"","<",">","="]`.

---

## Complete Patch Catalog (v1.0.0 -> v3.1.0)

### v3.1.0 — Cross-Engine Thinking Safety, `prefault()` Barrier, Schema LRU & Vision Caches

> **Links:** [Release `r9700-v3.1.0`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/releases/tag/r9700-v3.1.0) · [Changelog `v3.1.0`](CHANGELOG.md#v310---2026-12-29) · **Status:** Offline gates PASS (`222/222` Rust, `hostbench_test_perf` `2.15 s`, `vision_cache_test` `8/8`, `sample_test` `135/135`, `server_test` `221/221`, `gbnf_test` `34/34`) + **Track-4 GPU verified (`39.1 s` boot, `c=1 191.1` / `c=2 300.9`, `30.1K pf 4,638.0` / `0.415 s` warm, `VisionCache 3.34 MB`, `0` `swscaler`, `KFD=0`)**.

| Patch ID | Commit | Files / Symbols | Technical Mechanism & Verified Result |
|---|:---:|---|---|
| **`P3.1-1`** | [`f606d246`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/f606d246) | `core/sample/{sampler.h,sampler.cpp,sample_rust_ffi.h}`, `crates/rad-sample/src/{lib,sampler}.rs`, `tests/sample_test.cpp`, `Dockerfile` | **Thinking & Sampler Safety:** Added `effective_thinking_budget()` (`RADIANCE_THINK_MAX_FRAC=0.75`, clamped to `0.95`, active when `max_tokens >= 128`), `Sampler::attach_vocab()` think-boundary piece table (`rad_rust_sampler_is_think_boundary_piece`), `think_freeze`/`dry_floor` FFI and draft-walk enforcement, and baked `RADIANCE_DRY_RESET_ON_THINK_CLOSE=1`, `RADIANCE_THINK_MAX_FRAC=0.75`, `RADIANCE_THINK_SOFT_CLOSE_FRAC=0.65`, `RADIANCE_THINK_HESITATION_MAX_NGRAM_REPEAT=3`, `RADIANCE_THINK_HESITATION_MIN_TOK=384` into `Dockerfile`. **`sample_test`: `135/135` PASS.** |
| **`P3.1-2`** | [`f606d246`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/f606d246) | `core/runtime/ctx.h`, `core/device/aql.cpp` | **`!staging_` Guard & THP `prefault()` Barrier:** Guarded `Ctx::ct_on()` with `!staging_`. In `prefault()`, spawned all worker threads behind `std::atomic<bool> go` before calling `MADV_POPULATE_WRITE` in `64 MiB` chunks (`kChunk = 64 << 20`) to eliminate `mmap_lock` convoying during THP direct compaction. |
| **`P3.1-3`** | [`f606d246`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/f606d246) | `core/sample/{gbnf,grammar}.{h,cpp}`, `core/sample/sampler.cpp`, `tests/gbnf_test.cpp` | **Grammar Trigger Deferral & `O(1)` Schema LRU:** Added `allow_trigger` to `GbnfGrammar::accept_token()` / `GrammarBackend::accept_token()` so lazy grammars ignore tokens inside `<think>` via `accept_think`; raised `GbnfProgram::kMaxMasks` `512→4096`; replaced `SchemaCache` with bounded `O(1)` LRU (`std::unordered_map` + `std::list`, `kMaxEntries=256`, `kMaxBytes=64 MiB`, strong exception safety). **`gbnf_test`: `34/34` PASS.** |
| **`P3.1-4`** | [`f606d246`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/f606d246) | `core/mm/{media,processor}.cpp`, `core/{engine.h,engine_mm.cpp}`, `core/{transport_scope,vision_tag,vision_cache}.h`, `core/server/{request_scope.h,http.cpp,server.h,server.cpp}`, `core/CMakeLists.txt`, `tests/vision_cache_test.cpp` | **Vision `DecodeCache`, `YUVJ*` Fix & SHA-256 `VisionCache`:** Normalized `AV_PIX_FMT_YUVJ{420,422,444,440}P→YUV*` in `to_packed()`; added `RADIANCE_MEDIA_DECODE_CACHE=1` LRU `DecodeCache` (`kMaxEntries=32`, `kMaxBytes=64 MiB`, `kMaxRawBytes=8 MiB`); enabled `RAD_HAVE_VISION_DIGEST=1` (optional `OpenSSL::Crypto` + built-in SHA-256) request-scoped `VisionCache` (`max_entries=128`) generalized for untyped single-segment image towers. **`vision_cache_test`: `8/8`, `server_test`: `221/221`, Rust: `222/222` PASS.** |
| **`P3.1-D`** | [`4401fdc6`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/4401fdc6) | `.dockerignore` | **Build-Context Hygiene:** Excluded `target`, `docs`, `charts`, `assets`, and chart scripts from the Docker build context. |
| **`P3.1-5`** | [`d631d8f7`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/d631d8f7) | `core/server/dashboard_page.h`, `dashboard/THIRD-PARTY-LICENSES.txt`, `tests/ARTIFACTS` | **Dependabot Dashboard Digest Sync:** Re-synced `kPageSources` (`b3af5af4e2f7`), `shadcn 4.24.1` license record, and `tests/ARTIFACTS` SHA-256 (`58b98213...`) so `dashboard_page` and `artifact_sums` pass. |

---

### v3.0.0 — Qwen3.8-Flash-Next IQR-V4 512K YaRN Deployment, Rust Rewrite & `gfx1201` Kernels

> **Links:** [Release `r9700-v3.0.0`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/releases/tag/r9700-v3.0.0) · [Changelog `v3.0.0`](CHANGELOG.md#v300---2026-12-09)

| Patch ID | Commit(s) | Scope / Area | Technical Mechanism & Verified Result |
|---|:---:|---|---|
| **`P3.0-1`** | [`6f474028`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/6f474028) | `deploy/qwen38-radiance/`, `data/recipes/qwen4exp-iqr-v4.recipe`, `docs/LEGACY_REPOS_AUDIT.md`, `Dockerfile`, `README.md`, `CHANGELOG.md` | **Qwen3.8-Flash-Next Uncensored IQR-V4 `512K` YaRN-2x Release:** Added `radiance.yaml` (`rope-scaling: yarn:2`, `kv-cache-dtype: i8`, `state-cache-dtype: f32`, `placement: expert_tiered`, `max-num-seqs: 2`, `tp-wire: exact`, `DRY 0.5@1.75`), systemd unit, `qwen4exp-iqr-v4.recipe`, and legacy vLLM/R9V audit. Verified live **`197.1–265.8 tok/s` decode / `1.26–1.92 s` warm TTFT / `95.81 s` cold load.** |
| **`P3.0-2`** | [`8673e42f`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/8673e42f) | `crates/` (`14` domain crates + `rad-ffi`), `core/`, `arch/common/`, `libr4d/` | **Complete Host/Tools Rust Rewrite & `gfx1201` Optimizations:** Stripped dead `RAD_WITH_RUST` C++ fallbacks, wired `config`, `chatparse`, `tokenizer_regex`, `sampler`, `diagnose`, `oai`, `fleet`, and `rad-tools` to Rust (`90,925` LOC / `2.94 MB`), plus `gfx1201` L2/Infinity Cache retention, HC cleanup, Wave32 RoPE/attn, PLE `RAD_BUF_PERSIST`, and `dmt=4` MoE prefill tile. **15/15 crates, `239/239` CPU CTests, `8,644` ELF kernels (`0` spills).** |
| **`P3.0-3`** | [`c59a97e4`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/c59a97e4), [`d2f8bede`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/d2f8bede), [`8eff277e`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/8eff277e) | `Dockerfile`, `.gitattributes`, docs & chart baselines | **OCI Metadata & Anti-Loop Benchmark Docs:** Added OCI package link labels, `.gitattributes` generated-file rules, and Smart DRY + `exact` wire baseline docs (pre-fork history). |
| **`P3.0-M`** | [`f5c5d3fe`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/f5c5d3fe), [`36c4ec29`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/36c4ec29), [`4c451940`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/4c451940) | `SECURITY.md`, `dashboard/` | **Security Policy & Dashboard Deps:** Added `SECURITY.md` vulnerability reporting policy and bumped `minimatch`, `shadcn` (#1), and `cross-spawn` `7.0.6→7.1.2` (#2) in `/dashboard`. |

---

### v2.0.0 — Inherited 13-Crate Host Rust Rewrite & Pass 2 Optimizations

> **Note:** Inherited commit history prior to the `r9700-v3.0.0` Qwen3.8-Flash-Next branch tag (linked by verified commit SHA).

| Patch ID | Commit(s) | Scope / Area | Technical Mechanism |
|---|:---:|---|---|
| **`P2.0-1`** | [`bff8754b`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/bff8754b) | `crates/` (`13` crates + `rad-ffi`) | **Pass 1 Host Rust Rewrite:** Rewrote host subsystem modules in 13 runtime-dispatched Rust crates linked through `rad-ffi`. |
| **`P2.0-2`** | [`b5fd58e9`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/b5fd58e9) | `crates/rad-text/src/norm.rs`, `crates/rad-mem/src/prefix.rs`, `crates/rad-simd/src/{avx2,avx512}.rs`, `crates/rad-sample/src/gbnf_trie.rs` | **Pass 2 Rust Optimizations:** Zero-alloc NFC quick-check, bounds-free prefix chain hashing, Muła base64 SIMD LUT, and bounded GBNF trie thread pool. |
| **`P2.0-3`** | [`f2b31122`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/f2b31122), [`f375b2af`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/f375b2af) | `Dockerfile`, `CHANGELOG.md`, `README.md` | **v2.0.0 Release Packaging:** Reproducible Docker build with Rust 1.99.0 offline workspace build and paired GPU/KLD verification. |

---

### v1.0.0 – v1.2.0 — Inherited Affinity Pass 1 & DFlash2 `short_block` Base

> **Note:** Inherited commit history on top of upstream tag [`v1.0.0-upstream`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/9daa52a9) (linked by verified commit SHA).

| Patch ID | Commit(s) | Scope / Area | Technical Mechanism |
|---|:---:|---|---|
| **`P1.2-1`** | [`82512cf6`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/82512cf6) | `arch/qwen4exp_fp8/qwen4exp_fp8.cpp` | **DFlash2 Adaptive `short_block`:** Enabled Pass 2 `short_block` support for adaptive draft depth. |
| **`P1.2-2`** | [`bf2a8982`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/bf2a8982), [`c44f47ec`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/c44f47ec), [`9cc02348`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/9cc02348), [`65578f90`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/65578f90) | `README.md`, `CHANGELOG.md`, `data/recipes/` | **v1.2.0 Release Docs:** Archived `RAD2` format notes, KLD quality docs, and Hugging Face setup guide. |
| **`P1.1-1`** | [`0848e873`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/0848e873) | `core/device/{aql.cpp,device.h,dispatch.cpp}`, `core/engine_bringup.cpp`, `core/format/table_copy.cpp`, `core/sched/step_cost.h`, `libr4d/r4d_qsa_score_bf16.hip` | **Affinity Port Pass 1:** NUMA-0 bind / 24T prefault, bounded wait spin (`RADIANCE_HOST_WAIT_SPIN_US`), KFD preflight (`RADIANCE_KFD_PREFLIGHT`), QSA NT store toggle (`RADIANCE_QSA_SCORE_NT`), and speculative recovery v2 (`RADIANCE_SPEC_RECOVERY_V2`). |
| **`P1.0-1`** | [`9daa52a9`](https://github.com/drwolfen/qwen3.8-flash-next-r9700-radiance/commit/9daa52a9) | Upstream fork base (`v2.6.0` / `v1.0.0-upstream`) | **Radiance `v2.6.0` Base:** Initial upstream baseline with `README`, `spec.md`, and `docs/` synced to `v2.6.0`. |

---

## Hardware & Software Requirements

### Reference Machine Specification (`srv02`)

| Component | Specification |
|---|---|
| **GPUs** | **2 × AMD Radeon AI PRO R9700**, `gfx1201` (RDNA 4, Wave32, `TP=2`), **`31.86 GiB` VRAM / card** (`63.72 GiB` total), **`235 W` / `-70 mV` UV** |
| **CPU** | **2 × Intel Xeon Platinum 8160** (Skylake-SP), **`48C/96T`**, 2 NUMA nodes, **`AVX-512F/BW`**, **no VNNI/BF16** (`--cpuset-cpus=0-95`) |
| **Host RAM** | **`750 GiB` DDR4** across 2 NUMA nodes (hosts `12.73 GiB` active pool + `32.00 GiB` prefix cache + `7.05 GiB` checkpoints via NUMA-0 `2 MiB` THP) |
| **Interconnect** | Dual PCIe Gen3 x16 host/peer uplinks (`tp-wire: exact` for bit-exact all-reduces) |
| **Host OS & Stack** | **Ubuntu Linux**, **ROCm `10.1.0`** (`ARG ROCM_VERSION=10.1.0-full` in [`Dockerfile`](Dockerfile)), **FFmpeg `8.1.3`**, **Rust `1.99.0`**, Docker with `--security-opt seccomp=unconfined`, `GPU_MAX_HW_QUEUES=1`, `--group-add 44 --group-add 992` |

### Minimum Runtime Prerequisites

- **GPUs:** 2 × `32 GiB` `gfx1201` (RDNA 4) GPUs for `TP=2`, `512K` YaRN-2x context (`28.35 GiB/card` claimable, `25.99 GiB/card` elastic). Enable **Above 4G Decoding** and **Resizable BAR** in firmware.
- **RAM:** `>= 96 GiB` system RAM recommended (`host-pool-mib: 65536` cap + `32.00 GiB` prefix cache + `7.05 GiB` checkpoints + OS headroom).
- **Storage:** `>= 120 GiB` fast NVMe for the `113.32 GiB` `RAD2` `IQR-V4` container plus `/models/pcache-qwen38.bin` persistence.
- **Host kernel / Docker:** `amdgpu` driver supporting ROCm `10.1.0` (no host ROCm install required), `video`/`render` group GIDs (`getent group video render | cut -d: -f3` — `44` and `992` on Ubuntu), `--ipc=host`, `--ulimit memlock=-1`, `--security-opt seccomp=unconfined`, and `GPU_MAX_HW_QUEUES=1`.

### CPU ISA Runtime Dispatch (`CpuLevel`, `crates/rad-core/src/isa.rs` & `crates/rad-simd/src/dispatch.rs`)

Release binaries compile host C++ and Rust (`librad_rust.a`) with portable baseline flags (`RAD_CPU_ARCH=portable`, `0` violations under `scripts/audit_cpu_isa.py --mode portable`), then dispatch dynamically at runtime to the highest CPU ISA level supported by both the processor and OS:

| Level | Enum Variant | Required x86-64 Features | Compatible CPU Families |
|---:|---|---|---|
| `0` | `Scalar` | baseline `x86-64` (no `popcnt` required) | Any x86-64 CPU |
| `1` | `Sse4` | `popcnt`, `sse4.1`, `sse4.2` | Nehalem, Westmere, pre-AVX Xeons |
| `2` | `Avx` | `popcnt`, `sse4.1`, `sse4.2`, `avx` | Sandy Bridge, Ivy Bridge |
| `3` | `Avx2` | `popcnt`, `avx2`, `fma`, `f16c` | Haswell–Comet Lake, Alder/Raptor/Arrow Lake, Zen 1–3 |
| `4` | `Avx512` *(tested)* | `popcnt`, `avx2`, `avx512f`, `avx512bw`, `avx512dq`, `avx512vl` | **Skylake-SP (Xeon Platinum 8160)**, Cascade/Cooper/Ice Lake-SP, Sapphire/Emerald/Granite Rapids, Zen 4/5 |

---

## Usage, Agent Harness & Hermes Switching Instructions

### 1. Download `qwen3.8-next-flash-uncensored-iqr-v4.rad`

```sh
pip install -U huggingface_hub
mkdir -p /mnt/fast-storage/LLM-Models/radiance-qwen38-next-uncensored-iqr-v4
hf download StillDeadcode/qwen3.8-next-flash-uncensored-iqr-v4 \
  --local-dir /mnt/fast-storage/LLM-Models/radiance-qwen38-next-uncensored-iqr-v4
cp deploy/qwen38-radiance/radiance.yaml \
  /mnt/fast-storage/LLM-Models/radiance-qwen38-next-uncensored-iqr-v4/radiance.yaml
```

### 2. Pull the Verified `v3.0.0` Image & Launch on Dual R9700 (`gfx1201`)

Check `video` and `render` group GIDs (`getent group video render | cut -d: -f3` — `44` and `992` on Ubuntu 24.04) and confirm no other container holds `/dev/kfd` (`ls -A /sys/class/kfd/kfd/proc/` should be empty).

> Use `:v3.0.0` for verified GPU serving until `qwen38-radiance:v3.1.0` / `ghcr.io/drwolfen/qwen3.8-flash-next-r9700-radiance:v3.1.0` finishes Track-4 GPU verification.

```sh
docker pull ghcr.io/drwolfen/qwen3.8-flash-next-r9700-radiance:v3.0.0

docker run -d --name qwen38-radiance \
  --device=/dev/kfd --device=/dev/dri \
  --group-add 44 --group-add 992 \
  --ipc=host --ulimit memlock=-1 \
  --security-opt seccomp=unconfined \
  --cpuset-cpus=0-95 \
  -e GPU_MAX_HW_QUEUES=1 \
  -e RADIANCE_PLE_NUMA_THP=1 \
  -e RADIANCE_HOST_WAIT_SPIN_US=150 \
  -e RADIANCE_SPEC_RECOVERY_V2=1 \
  -e RADIANCE_QSA_SCORE_NT=0 \
  -e RADIANCE_KFD_PREFLIGHT=1 \
  -p 8000:8000 \
  -v /mnt/fast-storage/LLM-Models/radiance-qwen38-next-uncensored-iqr-v4:/models \
  ghcr.io/drwolfen/qwen3.8-flash-next-r9700-radiance:v3.0.0 \
  --config /models/radiance.yaml
```

For systemd deployment, install [`deploy/qwen38-radiance/qwen38-radiance.service`](deploy/qwen38-radiance/qwen38-radiance.service) after replacing `/path/to/radiance-qwen38-next-uncensored-iqr-v4` with your model directory.

### 3. Built-in `v3.1.0` Image `ENV` Defaults ([`Dockerfile`](Dockerfile))

| Variable | Default | Purpose |
|---|---|---|
| `GPU_MAX_ALLOC_PERCENT` / `GPU_MAX_HEAP_SIZE` | `100` / `100` | Full-card VRAM allocations and HIP heap growth |
| `RADIANCE_MEDIA_DECODE_CACHE` | `1` | LRU decoded image cache (`32` entries / `64 MiB` / `8 MiB` raw cap) |
| `RADIANCE_DRY_RESET_ON_THINK_CLOSE` | `1` | Resets DRY match state when closing `</think>` |
| `RADIANCE_THINK_MAX_FRAC` | `0.75` | Caps `thinking_budget` to `floor(max_tokens * 0.75)` when `max_tokens >= 128` |
| `RADIANCE_THINK_SOFT_CLOSE_FRAC` | `0.65` | Triggers soft-close at `65%` of effective thinking budget |
| `RADIANCE_THINK_HESITATION_MAX_NGRAM_REPEAT` | `3` | Maximum repeated n-gram threshold inside `<think>` |
| `RADIANCE_THINK_HESITATION_MIN_TOK` | `384` | Minimum thinking tokens before hesitation repeat detection activates |

### 4. OpenAI API & Reasoning Effort Flags (`~96 s` Cold Load)

[`deploy/qwen38-radiance/radiance.yaml`](deploy/qwen38-radiance/radiance.yaml) maps `high=xhigh` with `thinking-token-budget: 24576` and anti-loop DRY defaults:

```sh
# Health / model listing
curl -sf http://127.0.0.1:8000/v1/models

# Smartest profile (xhigh reasoning + DRY + thinking budget)
curl -sf http://127.0.0.1:8000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "qwen3.8-flash-next-uncensored",
    "reasoning_effort": "xhigh",
    "thinking_token_budget": 24576,
    "temperature": 1.0,
    "top_p": 0.95,
    "top_k": 20,
    "min_p": 0.01,
    "presence_penalty": 0.35,
    "repeat_last_n": 128,
    "dry_multiplier": 0.5,
    "dry_base": 1.75,
    "dry_allowed_length": 4,
    "dry_penalty_last_n": 2048,
    "dry_sequence_breakers": ["\n",":","\"","<",">","="],
    "max_tokens": 32768,
    "messages": [{"role": "user", "content": "Compute 17 * 23."}]
  }'

# Non-thinking fast call
curl -sf http://127.0.0.1:8000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "qwen3.8-flash-next-uncensored",
    "chat_template_kwargs": {"enable_thinking": false},
    "max_tokens": 256,
    "messages": [{"role": "user", "content": "Answer with one word: 2+2=?"}]
  }'
```

### 5. Hermes Agent Switching (`switch-heavy-engine.sh`)

On `srv02`, heavy engines sharing `:8000` (`qwen38-radiance.service`, `ling33-radiance.service`, `qwen4-radiance.service`, `deepseek-v41-affinity.service`, `nemochonk-radiance.service`) are mutually exclusive and switched cleanly (KFD release wait, boot default update, Hermes `config.yaml` sync, and gateway restart) via:

```sh
~/.local/bin/switch-heavy-engine.sh status
~/.local/bin/switch-heavy-engine.sh qwen38
# Optional: skip restarting hermes-gateway.service
~/.local/bin/switch-heavy-engine.sh qwen38 --no-hermes-restart
```

---

## Documentation & License

| Document | Contents |
|---|---|
| [`CHANGELOG.md`](CHANGELOG.md) | Release history (`v3.0.0` → `v3.1.0`) |
| [`deploy/qwen38-radiance/radiance.yaml`](deploy/qwen38-radiance/radiance.yaml) | Production `512K` YaRN-2x `expert_tiered` config |
| [`deploy/qwen38-radiance/qwen38-radiance.service`](deploy/qwen38-radiance/qwen38-radiance.service) | Production systemd unit template |
| [`data/recipes/qwen4exp-iqr-v4.recipe`](data/recipes/qwen4exp-iqr-v4.recipe) | `IQR-V4` quantization recipe |
| [`docs/LEGACY_REPOS_AUDIT.md`](docs/LEGACY_REPOS_AUDIT.md) | Legacy vLLM / R9V optimization audit |
| [`docs/AFFINITY_PORT_AUDIT.md`](docs/AFFINITY_PORT_AUDIT.md) | Affinity port audit |
| [`docs/PEER_ENGINES_AUDIT.md`](docs/PEER_ENGINES_AUDIT.md) | Cross-engine peer audit |
| [`docs/GUIDE.md`](docs/GUIDE.md) | Configuration keys, tuning, HTTP & WS API reference |
| [`docs/TOOLS.md`](docs/TOOLS.md) | CLI tools (`rad-convert`, `rad-info`, `rad-kbench`, `rad-sidecar`, `rad-yaml`) |
| [`SECURITY.md`](SECURITY.md) | Vulnerability reporting policy |
| [`LICENSE`](LICENSE) / [`NOTICE`](NOTICE) | Apache-2.0 engine license & notices |

Engine licensed under [Apache-2.0](LICENSE) (copyright Deadcode and the radiance contributors; keep [`NOTICE`](NOTICE) with copies/derivatives). Model weights retain their respective upstream licenses.
