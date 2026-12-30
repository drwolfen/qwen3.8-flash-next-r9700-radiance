# Changelog

All notable changes to `qwen3.8-flash-next-r9700-radiance` (fork of [StillDeadcode/radiance](https://codeberg.org/StillDeadcode/radiance) `v2.6.0` tuned for dual AMD Radeon AI PRO R9700 `gfx1201` + dual Intel Xeon Platinum 8160 AVX-512 hosts serving **Qwen3.8-Flash-Next Uncensored IQR-V4**).

## [v3.1.0] - 2026-12-29

### Added & Changed (Cross-Engine Backports — Track-4 Dual-R9700 GPU Verified)
- **Thinking & Sampler Safety (`f606d246` — `crates/rad-sample/src/{lib,sampler}.rs`, `core/sample/{sample_rust_ffi.h,sampler.h,sampler.cpp}`, `tests/sample_test.cpp`):**
  - Added `effective_thinking_budget()` (`RADIANCE_THINK_MAX_FRAC=0.75`, clamped to `0.95`, applied when `max_tokens >= 128`).
  - Added `Sampler::attach_vocab()` think-boundary piece flags (`rad_rust_sampler_is_think_boundary_piece`), `think_freeze` / `dry_floor` FFI, `accept_think` tracking, and draft-walk enforcement.
  - Added `RADIANCE_DRY_RESET_ON_THINK_CLOSE=1`, `RADIANCE_THINK_SOFT_CLOSE_FRAC=0.65`, `RADIANCE_THINK_HESITATION_MAX_NGRAM_REPEAT=3`, and `RADIANCE_THINK_HESITATION_MIN_TOK=384` defaults in `Dockerfile`.
- **Runtime & THP `prefault()` Hardening (`f606d246` — `core/runtime/ctx.h`, `core/device/aql.cpp`):**
  - Guarded `Ctx::ct_on()` with `!staging_`.
  - Updated `prefault()` to spawn all workers behind an `std::atomic<bool> go` launch barrier before entering `MADV_POPULATE_WRITE`, chunking at `64 MiB` (`kChunk = 64 << 20`) to eliminate `mmap_lock` convoying during THP direct compaction.
- **Grammar Trigger Deferral & `O(1)` Schema LRU (`f606d246` — `core/sample/{gbnf,grammar}.{h,cpp}`, `core/sample/sampler.cpp`, `tests/gbnf_test.cpp`):**
  - Added `allow_trigger` to `GbnfGrammar::accept_token()` / `GrammarBackend::accept_token()` so lazy grammars ignore tokens inside `<think>`.
  - Raised `GbnfProgram::kMaxMasks` from `512` to `4096`.
  - Replaced `SchemaCache` with bounded `O(1)` LRU (`std::unordered_map` + `std::list`, `kMaxEntries=256`, `kMaxBytes=64 MiB`, strong exception safety).
- **Vision `DecodeCache`, `swscaler` Fix & SHA-256 `VisionCache` (`f606d246` — `core/mm/{media,processor}.cpp`, `core/{engine.h,engine_mm.cpp}`, `core/{transport_scope,vision_tag,vision_cache}.h`, `core/server/{request_scope.h,http.cpp,server.h,server.cpp}`, `core/CMakeLists.txt`, `tests/vision_cache_test.cpp`):**
  - Normalized `AV_PIX_FMT_YUVJ{420,422,444,440}P→YUV*` before `sws_getCachedContext()` in `to_packed()`.
  - Added `RADIANCE_MEDIA_DECODE_CACHE=1` LRU `DecodeCache` (`kMaxEntries=32`, `kMaxBytes=64 MiB`, `kMaxRawBytes=8 MiB`) for decoded image `Item`s.
  - Enabled `RAD_HAVE_VISION_DIGEST=1` (optional `OpenSSL::Crypto` + built-in SHA-256) request-scoped `VisionCache` (`max_entries=128`) generalized for untyped single-segment image towers.
- **Docker Build Hygiene (`4401fdc6`), Dashboard Digest Sync (`d631d8f7`) & Standardized Docs/Charts:**
  - Excluded `target`, `docs`, `charts`, `assets`, and chart scripts from the Docker build context.
  - Re-synced `core/server/dashboard_page.h` (`kPageSources = b3af5af4e2f7`), `dashboard/THIRD-PARTY-LICENSES.txt` (`shadcn 4.24.1`), and `tests/ARTIFACTS` after Dependabot PRs #1/#2 so `dashboard_page` and `artifact_sums` pass.
  - Added `scripts/gen_qwen38_charts.py` and dark-theme SVGs under `docs/charts/` (`decode_progression.svg`, `prefill_512k_scaling.svg`, `vram_host_budget_512k.svg`) with verified Track-4 GPU metrics.
  - Standardized `README.md` with patch catalog (`v1.0.0 -> v3.1.0`), `srv02` hardware & `CpuLevel` dispatch table, `Dockerfile` `ENV` defaults, API/Hermes switching guide, and removed trailing upstream boilerplate.

### Verified (`v3.1.0` Offline & Track-4 Dual-R9700 GPU on `f606d246`)
- **Offline & Host Gates:** `222/222` Rust workspace tests, `vision_cache_test` `8/8`, `sample_test` `135/135`, `server_test` `221/221`, `gbnf_test` `34/34`, and `1/1` uncontended `hostbench_test_perf` (`2.15 s`) PASS.
- **Track-4 Dual-R9700 GPU Verification (`qwen38-radiance:v3.1.0`):** Boot `39.1 s` (`30.71 GiB`/card, `48,640` pcache entries / `194,560` tok loaded in `5.7 s`, `7.58 GiB` KV = `1,048,604` tok), `c=1` median **`191.10 tok/s`** (`0.039–0.043 s` TTFT, `bench_track4.py` 256t SSE), `c=2` agg **`300.90 tok/s`** (`320.83 tok/s` sum stream), `30.1K` cold prefill **`4,638.0 tok/s`** (`6.494 s` cold, **`0.415 s` warm** / `28,672` cached, `needle_ok=true`), Vision `0.299 / 0.287 s` (`I vision cache reused 2 image(s), 3344104 bytes retained`, **`0` `swscaler`**), `THINK_MAX_FRAC=0.75` (`193/256` tok, `291` content chars), and `KFD=0`.

## [v3.0.0] - 2026-12-09

### Added & Changed (Qwen3.8-Flash-Next Uncensored IQR-V4 Configuration + Radiance v3.0.0 Engine)
- **Dedicated `qwen3.8-next-flash-uncensored-iqr-v4.rad` Configuration & Deployment (`deploy/qwen38-radiance/`):**
  - Tuned for [`StillDeadcode/qwen3.8-next-flash-uncensored-iqr-v4`](https://huggingface.co/StillDeadcode/qwen3.8-next-flash-uncensored-iqr-v4) (`113.32 GiB` `RAD2`, `qwen4exp`, 48 layers, 512 routed experts top-10 + 1 shared, protected BF16 outliers, native MTP-3 + vision tower).
  - **512K Context via YaRN 2x (`rope-scaling: yarn:2`, `max-model-len: 524288`):** Extends native `262,144` context to `524,288` tokens at load time without reconverting `.rad`.
  - **High-Precision `i8` QSA KV Cache (`kv-cache-dtype: i8`, `state-cache-dtype: f32`):** Allocates `7.58 GiB/card` = `1,048,604` KV tokens (`2.0 × 524,288` slots) under `max-num-seqs: 2`, lending up to `7.36 GiB/card` back to routed experts while idle (`18.41 GiB/card` base experts). Confirmed `fp8` KV is unavailable for paged QSA (`head_dim=256, gqa=12`) in `libr4d`, and `i8` (`7`-bit mantissa + per-(token, head) `f16` scale) preserves higher attention accuracy.
  - **Smartest Reasoning & Anti-Repetition Profile:** `tp-wire: exact`, `reasoning-effort-map: high=xhigh`, `thinking-token-budget: 24576`, `presence-penalty: 0.35`, `min-p: 0.01`, and DRY (`0.5@1.75`, `allowed-length: 4`, `penalty-last-n: 2048`, `dry-sequence-breakers: ["\n",":","\"","<",">","="]`).
  - **Host RAM Offload & Prefix Caching:** `host-pool-mib: 65536`, `embedding-placement: ram`, `vision-tower-placement: ram`, `ngram-placement: ram`, `prefix-cache-mib: 32768` (`~2.28M` cached tokens), `checkpoint-slots: 64` (`7.05 GiB`), `prefix-cache-save: /models/pcache-qwen38.bin`, and `data/recipes/qwen4exp-iqr-v4.recipe`.
- **Legacy vLLM / R9V Optimization Audit (`docs/LEGACY_REPOS_AUDIT.md`):**
  - Audited `drwolfen/radiance-vllm-r9700` (`v0.11.0`) and `drwolfen/radiance-vllm-qwen4exp` (`R9V v0.4.4-radiance.1`), documenting already-surpassed optimizations, `max-num-seqs: 2` under `expert_tiered`, and the `planner.cpp` / `engine_bringup.cpp` `--expert-pin-top` + `--copyless-residents` host-copy deduplication finding.
- **Inherited Radiance `v3.0.0` Rust Host/Tools Rewrite & `gfx1201` Kernel Optimizations:**
  - **14 Rust domain crates + `rad-ffi` (`90,925` LOC / `2.94 MB` = `25.5%` authored host bytes / `34.0%` host LOC):** Stripped dead `RAD_WITH_RUST` C++ fallbacks (`-3,089` LOC across 45 `core/` files), wired `rad-tools`, zero-alloc NFC, bounds-free hash, Muła `VPSHUFB` base64, and bounded GBNF thread pool.
  - **RDNA4 (`gfx1201`) Tuning (`libr4d`, `libgeneric`, `libhalo`, `arch/common`):** Locked `RADIANCE_MOE_NT_LOAD=0` & `RADIANCE_LOGITS_NT_LOAD=0` for 64 MB Infinity Cache retention, selective `RADIANCE_GDN_RU_NT_MB=16`, Wave32 coalesced RoPE/attn, dead HC alloc removal + `fmaf`, PLE zero-bounce `b_embd` + vectorized `embed_lookup_q_bf16`, `dmt=4` 64-row MoE prefill tile, NUMA-0 2 MiB THP staging (`RADIANCE_PLE_NUMA_THP=1`), bounded pre-futex AQL wakeup spin (`RADIANCE_HOST_WAIT_SPIN_US=150`), and KFD preflight (`RADIANCE_KFD_PREFLIGHT=1`).
- **Docker Packaging (`Dockerfile`):**
  - Reproducible `FROM scratch` multi-stage build (`ROCm 10.1.0-full`, `FFmpeg 8.1.3`, `Rust 1.99.0`) with `org.opencontainers.image.*` OCI metadata linked to `drwolfen/qwen3.8-flash-next-r9700-radiance`.

### Verified (`v3.0.0` Gates & Live `qwen3.8-flash-next-uncensored`)
- **Engine Gates:** All 15 Rust crates pass `RUSTFLAGS="-D warnings" cargo test --offline --workspace --release`, `audit_cpu_isa.py --mode portable` `0` violations across 7 targets, `239/239` CPU CTests (`0` failures), `8,644` multi-bundle `.hip_fatbin` kernels (`0` normalized spill regressions).
- **200K / `seqs=8` Baseline Suite (`i8` KV, `tp-wire: exact`, `state-cache-dtype: f32`):** Decode `c1` **`236.94 tok/s`**, `c4` **`459.75 tok/s` agg** (`114.94 tok/s` per stream), `cardclock` **`215.9 tok/s` eng** (`10.81 ms/step`, `accept 0.498`), cold prefill `4K / 16K / 64K` **`3,636.3 / 4,122.0 / 4,178.9 tok/s`**.
- **Live 512K YaRN-2x / `seqs=2` Production Verification:** Cold load `95.81 s`, zero warnings/errors, `max_model_len=524288` on `:8000`, smoke check (`YARN512_OK`, `draft_n=6`, `draft_n_accepted=4`), live multi-turn `132K–138K` context agent/tool/vision sessions at **`197.1–265.8 tok/s`** (`TTFT 1.26–1.92 s` on warm prefix cache).
