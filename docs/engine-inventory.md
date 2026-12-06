# Windows Pascal engine inventory

The packages below target workflows on GeForce Pascal. Each entry identifies the source revision, the public binary or the original CI artifact, and where the modifications were made. Model weights and runtime configuration belong to the deployment.

| Use | Engine package | Provenance |
|---|---|---|
| LLM and vision | [PrismML Qwen4 Pascal 0.1.1](https://github.com/n3me5is-git/pascal-inference-engines/releases/tag/prism-qwen4-pascal-v0.1.1) | Local patch stack on PrismML |
| STT and diarization | [NeMo Speech 0.3.1 Pascal CUDA](https://github.com/n3me5is-git/pascal-inference-engines/releases/tag/nemo-speech-pascal-v0.3.1) | Local build and packaging recipe on NVIDIA NeMo-Speech.cpp |
| TTS | [Audio.cpp v0.9.6 candidate 47571155611](https://github.com/n3me5is-git/pascal-media-engines/releases/tag/candidate-47571155611) | Local Zonos3 Mini and VoxCPM2 patch |
| OCR | [llama.cpp b12931 candidate 47571155611](https://github.com/n3me5is-git/pascal-media-engines/releases/tag/candidate-47571155611) | Upstream MiniCPM support and experimental DSpark profile. Local build recipe for native Pascal |
| Images | [TaggerBook stable-diffusion.cpp DP4A AVX2](https://github.com/TaggerBook/sd-cpp-pascal-dp4a/blob/9d571b46b63169f1837bb53da6fa74a3445aa6d1/bin/sd-cli_DP4a_AVX2.exe) | Third-party code and binary |
| Music | [HOT-Step CPP v1.6.0 CUDA 12.8](https://github.com/scragnog/HOT-Step-CPP/releases/tag/v1.6.0) | Official upstream package from scragnog |

## PrismML

The Qwen4 package comes from [run 47556953771](https://github.com/n3me5is-git/pascal-inference-engines/actions/runs/47556953771), recipe commit `a5c48101d3d1770b8f4c05696163574c0de751f3`, and upstream [PrismML f702476](https://github.com/PrismML-Eng/llama.cpp/tree/f70247610e588c7f843349f769c9a6fe7f683695). The [workflow](https://github.com/n3me5is-git/pascal-inference-engines/blob/a5c48101d3d1770b8f4c05696163574c0de751f3/.github/workflows/build-prism-pascal.yml) checks and applies the [patches in order](https://github.com/n3me5is-git/pascal-inference-engines/tree/a5c48101d3d1770b8f4c05696163574c0de751f3/patches). For a source replay, check out that recipe commit on a branch named `prism-pascal-qwen4`. Its workflow uses the branch name to select the Qwen4 stack. The package uses CUDA 12.4.1 and native `sm_61`.

The 0.1.1 ZIP is the byte-identical Actions archive. Its SHA-256 is `36a4bb150804bdfaa71f9d6c6999996f95a525ad95f3f2e4948498b5129b3845`. The earlier 0.1.0 release asset has build commit `cd4caec4c3c6fb121a584ac9d1620e7ac2ec57d9` in `BUILD.txt`, with different `llama-server.exe` and `ggml-cuda.dll` bytes. Its tag and package are retained for existing downloads.

## NeMo Speech

[Run 47454186799](https://github.com/n3me5is-git/pascal-inference-engines/actions/runs/47454186799) built the [NVIDIA source at abb0523](https://github.com/NVIDIA/NeMo-Speech.cpp/tree/abb0523d8c9cd47737ebf0f6cbe389e5537ff0f8) by using the upstream Windows builder, HTTP support, the ASR profile, CUDA 12.8.1 and `61-real`. The [exact recipe](https://github.com/n3me5is-git/pascal-inference-engines/blob/55ab5bb69a28170f117882384b86471b1f38da7d/.github/workflows/build-nemo-pascal.yml) pins NeMo and thereby pins its llama.cpp submodule at `bd4f514db14d87fded667787a7a963bfbaa98e89`. The [packaging diff](../patches/nemo-cudart-package.patch) copies `cudart64_12.dll` before the dependency audit. The original build embeds the same change inline.

The release binary is the original inner ZIP, SHA-256 `03bb7a17184c1d4ae20dd276ee1241341ed1fdae8e53ee4205b90744cd4f115c`. Download the ZIP, `SHA256SUMS.txt` and the CUDA architecture listing from the release. Extract the package and run `bin\nemo-speech.exe doctor` from its root on the target machine before starting its HTTP service. Use Parakeet TDT for batch recognition, Nemotron 3 Diarization for speaker labels, and Nemotron Streaming for streaming recognition.

## Audio.cpp and MiniCPM OCR

The [source and operational notes](https://github.com/n3me5is-git/pascal-media-engines) cover the shared CUDA dependency archive, the upstream pin for each engine and the [Audio.cpp source diff](https://github.com/n3me5is-git/pascal-media-engines/blob/728c737e68079b654138b75f58d550ae79883270/patches/audio-cpp-v0.9.6-tts-reuse.patch). The release tag points at the exact successful [CI recipe](https://github.com/n3me5is-git/pascal-media-engines/actions/runs/47571155611). The CUDA dependency archive is extracted once and added to the relevant process's `PATH`. Surround a DSpark evaluation with the same model, projector, layout SDK and backend settings.

## Third-party image and music engines

- **Stable diffusion DP4A.** TaggerBook publishes the [AVX2 binary, patch sources and build instructions](https://github.com/TaggerBook/sd-cpp-pascal-dp4a/tree/9d571b46b63169f1837bb53da6fa74a3445aa6d1). The benchmarked executable matched the published Git blob `b2fe1ba73d737f4bff7df50d1be0215b7bdf0748`. Its file SHA-256 is `3b65194505ae297a321d3fe853939ef154ca5a8ec4c6ed7a96f117eff2fc9f2b`. The patches target [stable-diffusion.cpp b9d7176](https://github.com/leejet/stable-diffusion.cpp/tree/b9d7176bf88fe465576e0aafbe47ba253ffcfc2c) and [ggml d803c238](https://github.com/ggml-org/ggml/tree/d803c238f67915fb825a9aa4df27b99356d51597). The publisher describes the binary as CUDA 12.9. Runtime DLLs can be supplied separately. The CLI enables the DP4A path via `--dp4a`.
- **HOT-Step CPP.** The exact upstream build recorded for the music tests is `HOT-Step-CPP-v1.6.0-win-x64-cuda12.8.zip`, using the [source at 335e378](https://github.com/scragnog/HOT-Step-CPP/tree/335e378dca17c253a4a55dc612e9e1bc885e0aaa) and its [release workflow](https://github.com/scragnog/HOT-Step-CPP/blob/335e378dca17c253a4a55dc612e9e1bc885e0aaa/.github/workflows/release.yml). GitHub lists SHA-256 `295bf806ea881ae04ea267c94ed5041e883cc359304c187c2b1d45b83046f3f1`. The compatibility package was used with ACE-Step, Stable Audio and MiniMax. The separate `cuda12-volta` artifact targets `70-real`.

Use the original publishers' downloads and source links for these engines. Each publisher maintains its own CPU, GPU and driver support.
