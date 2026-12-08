# Qwen4 35B-A3B on GTX 1070 Ti

The test system uses Windows 10, a GTX 1070 Ti with 8 GB of VRAM, a Ryzen 5 1600 and 16 GB of RAM. Both engines read the Unsloth UD-IQ2_XXS weights and the IQ4_NL PLE table from the same physical C SSD. Strata's GGUF preparation leaves the routed expert and PLE bytes intact and converts some dense tensors to its supported layouts.

The server uses one slot at 32,768 tokens. The Italian text fixtures return up to 256 greedy tokens with reasoning disabled. Prism uses Turbo3 KV and its Qwen4 image projector in on-demand mode. Strata uses int8 KV. The prompt processing and decode values come from the engine timing fields. Request latency starts after the model is ready.

| Configuration | Prompt | Prefill tok/s | Decode tok/s | Request time |
|---|---:|---:|---:|---:|
| Strata 0.1.77 CUDA 12 baseline | 11,525 | 490.2 | 38.5 | 30.18 s |
| Strata 0.1.77 CUDA 12 baseline | 25,029 | 479.8 | 38.0 | 58.98 s |
| Strata Terminal fork with upstream Pascal opt-in | 11,525 | 496.4 | 37.3 | 30.10 s |
| Strata Terminal fork with upstream Pascal opt-in | 25,029 | 478.5 | 42.3 | 58.43 s |
| Strata Terminal fork with suffix and prompt lookup off | 11,525 | 487.0 | 38.0 | 30.43 s |
| Strata Terminal fork with suffix and prompt lookup off | 25,029 | 473.0 | 39.7 | 59.40 s |
| Prism Host build, ranked, no pinned expert tier | 11,525 | 299.4 | 23.68 | 49.29 s |
| Prism Host build, ranked, 512 MiB pinned tier | 11,525 | 305.1 | 24.43 | 48.24 s |
| Prism Host build, ranked, no pinned expert tier | 25,029 | 385.7 | 24.32 | 77.98 s |
| Prism Host build, ranked, 512 MiB pinned tier | 25,029 | 421.8 | 23.70 | 71.12 s |

These are individual measurements. Prism reused 13 prefix tokens on the second prompt in each host-tier sequence. The Windows file cache and earlier requests can affect both engines. In the 25,029-token Pascal opt-in run, Strata accepted 19 of 39 proposed suffix tokens. Keep speculation and the cache format controlled when comparing kernels.

The pinned tier stored 610 experts in 511.89 MiB. The engine's I/O counters reported bytes copied from that tier during prefill. The run with 512 MiB started in 40.42 s and the following run with the tier off started in 18.11 s. Those runs read 9.61 GB and 3.08 GB from C during startup. Alternate the order and separate cold loads from warm workers before drawing conclusions about startup.

The first Prism ranking comparison produced different greedy text. A no-ranking repeat also diverged from its first run and then matched the ranked run on the 16-token replay. Keep the experimental cache policies opt-in until repeated long-prompt comparisons establish their performance and output stability.

Three synthetic requests each produced separate coding, creative writing and science rankings from the Traced build. On a creative prompt held out from calibration, the generic Basalt profile produced 306.0 / 23.89 tok/s in 48.37 s and the trained profile produced 338.6 / 23.95 tok/s in 44.72 s. Both used the same build and a 512 MiB pinned tier. The latter was tested second.

The HostOnly build adds a profile mode that pins ranked experts in RAM without seeding VRAM. On 25,029 tokens, it produced 412.3 / 23.02 tok/s in 73.38 s, compared with 399.9 / 24.37 tok/s in 74.47 s with ranking and pinned residency disabled. On 11,525 tokens the respective elapsed times were 53.47 and 52.62 s. [HostOnly build](https://github.com/n3me5is-git/pascal-inference-engines/actions/runs/48119651389)

[Prism Host build](https://github.com/n3me5is-git/pascal-inference-engines/actions/runs/48110650065) · [Strata Terminal Pascal preview](https://github.com/n3me5is-git/Strata/releases/tag/pascal-terminal-v0.2.29-preview.1) · [Upstream Strata CUDA release](https://github.com/Niko1221/Strata/releases/tag/v0.2.29)
