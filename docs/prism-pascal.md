# PrismML Pascal patch map

The [0.1.1 Windows release](https://github.com/n3me5is-git/pascal-inference-engines/releases/tag/prism-qwen4-pascal-v0.1.1) is the binary from run 47556953771. The [pinned recipe](https://github.com/n3me5is-git/pascal-inference-engines/blob/a5c48101d3d1770b8f4c05696163574c0de751f3/.github/workflows/build-prism-pascal.yml) and [full patch directory](https://github.com/n3me5is-git/pascal-inference-engines/tree/a5c48101d3d1770b8f4c05696163574c0de751f3/patches) identify the exact sources. The local patches apply atop [PrismML f702476](https://github.com/PrismML-Eng/llama.cpp/tree/f70247610e588c7f843349f769c9a6fe7f683695).

| Area | Source patches and purpose |
|---|---|
| Pascal kernels | **prism-pascal-sm61**, **prism-pascal-attention**, **prism-gdn-sm61** and **prism-turbo3-sm61** contain Pascal dispatch, attention, recurrent GDN and compressed KV work. |
| Dense ternary | **prism-ptq1-2col-bare** and the Pascal kernel overlays cover PTQ1_0 fast paths. Kernel activation depends on the shape and the selected profile. |
| Runtime tuning | **prism-profile-options**, **prism-arg-callbacks**, and **prism-experiments** expose selectors and experimental paths. **prism-prefill-adaptive-pack** covers prefill work. |
| Qwen4 MoE | **prism-qwen4-compat**, **prism-moe-ssd**, **prism-moe-frequency**, and **prism-moe-prefill-pipeline** cover compatibility, SSD-backed weights, expert residency and prefill staging. |
| Vision and speculative decoding | **prism-vision-on-demand** adds on-demand projector placement. **prism-mtp-media-tail** handles the interaction between media and the draft tail. |
| Routing and resource controls | **prism-router-resource** extends router controls for resource pressure and pausing. |

For Bonsai 27B on the GTX 1070 Ti, the measured reference uses Turbo3 on the target, Q4_0 on the draft, MTP 1 with a 1,024-token draft window, GDN chunk 16 and decode CUDA graphs. For Qwen4, the measured daily control uses normal GGUF shards on NVMe, a 4 GiB expert cache, Turbo3 and MTP off. The experimental sidecar, resident reorder and adaptive MTP have their own results.

Load vision using the projector that matches the exact GGUF. Record measurements separately for text-only execution, a resident projector and the load-on-demand configuration. Benchmark notes should name the package commit and preserve the original baseline. [Test results](pascal-benchmarks.md)
