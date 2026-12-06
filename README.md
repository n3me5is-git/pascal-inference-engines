# Pascal Inference Engines

Reproducible Windows inference builds for GeForce Pascal GPUs with CUDA compute capability 6.1. The flagship PrismML package covers dense ternary models such as **Bonsai** and mixture-of-experts models such as **Qwen4**. The project also tracks matched audio, speech, OCR, image and music engines.

## Downloads

| Release | Use |
|---|---|
| [PrismML Pascal 0.1.1](https://github.com/n3me5is-git/pascal-inference-engines/releases/tag/prism-qwen4-pascal-v0.1.1) | Bonsai, Qwen4, vision and embeddings using the pinned PrismML patch stack |
| [NeMo Speech CUDA Pascal 0.3.1](https://github.com/n3me5is-git/pascal-inference-engines/releases/tag/nemo-speech-pascal-v0.3.1) | Parakeet, Nemotron speech and diarization |
| [Audio.cpp and MiniCPM Pascal](https://github.com/n3me5is-git/pascal-media-engines/releases/tag/candidate-47571155611) | TTS and experimental MiniCPM OCR recipes from the media repository |

Use the [engine inventory](docs/engine-inventory.md) for precise provenance, CUDA versions, dependencies and upstream media releases. Verify the SHA-256 listed in each release and extract the complete ZIP. GGUF weights, drafters and multimodal projectors are obtained from their publishers.

## What was changed

PrismML includes runtime-selectable Pascal work for ternary matrix multiplication, attention and GDN, along with a Qwen4 path that keeps a configurable expert cache in VRAM and streams expert weights from SSD. The release includes options for vision projector placement, QSA and experimental speculative and storage paths. See [the patch map](docs/prism-pascal.md) for the source and status of each change.

NeMo uses a pinned native sm_61 CUDA build and includes the required runtime DLL. The [NeMo packaging diff](patches/nemo-cudart-package.patch) records the local source change. Audio.cpp and MiniCPM have their own reproducible recipes and patches. [Media engine repo](https://github.com/n3me5is-git/pascal-media-engines)

## Measured on Pascal

The test system used a GTX 1070 Ti 8 GB, Ryzen 5 1600, 16 GB RAM and Windows 10.

| Model and test | Prefill | Decode |
|---|---:|---:|
| Bonsai 2.5 27B PTQ1_0, 32K allocated, 5,579 prompt tokens, MTP 1 | 158.34 tok/s | 23.39 tok/s |
| Qwen4 35B-A3B UD-IQ2_XXS, 32K allocated, second request with 25,029 prompt tokens, NVMe | 299.6–311.4 tok/s | 16.55–19.58 tok/s |
| Qwen4 same request and settings, SATA SSD | 258.4–274.2 tok/s | 15.69–15.80 tok/s |

These are separate workloads and recipe revisions. First-request Qwen4 prefill was slower on both disks. The [test notes](docs/pascal-benchmarks.md) separate first and later requests, describe the controls, and record experiments that slowed down the tested configuration.

## Build and verification

The Windows workflows fetch exact upstream sources, apply patches in order and inspect the compiled CUDA binary for native sm_61 code. [PrismML source and workflow](docs/engine-inventory.md#prismml) · [NeMo source and workflow](docs/engine-inventory.md#nemo-speech)

For an inference comparison, keep model hashes, prompt, context, batch, KV format, projector and draft settings fixed. Record first-token latency, actual evaluated input tokens, decode speed and dedicated and shared VRAM. [Historical Bonsai builds and tuning](docs/bonsai-reference.md) · [Runtime switches](docs/runtime-switches.md)
