# Qwen4-35B-A3B recurrent-depth preview

This Windows candidate uses CUDA 12.4.1 and native Pascal `sm_61` kernels. It builds on the [PrismML Pascal 0.1.1 patch series](https://github.com/n3me5is-git/pascal-inference-engines/releases/tag/prism-qwen4-pascal-v0.1.1), at upstream revision `f70247610e588c7f843349f769c9a6fe7f683695`.

The model shares its weights and MoE experts across passes. Each extra pass has its own KV, QSA indexer, and GDN state. The experimental bridge stays on CPU. The normal depth, `--loop-passes 1`, uses the stock graph.

For T2, launch the same Qwen4 GGUF and add these arguments to the server command.

```powershell
--loop-passes 2 --loop-adapter '.\default_t2\loop_adapter_mlx.safetensors' --spec-type none
```

For T3, use `--loop-passes 3` and the matching sidecar from `default_t3`. Each directory contains a `loop_adapter_mlx.safetensors` file and its same-stem JSON. Obtain the MIT-licensed v2.2 bundles from the [pinned adapter revision](https://huggingface.co/sliderforthewin/Looped-Qwen4-35B-A3B/tree/b824030/sushi). The release ZIP contains the engine, runtime libraries and checksums. Model and adapter weights are separate downloads.

Depth is selected at model load. Use one fixed depth per worker and test the optional passes with speculative decoding disabled. The hosted runner checks compilation, CLI options, and embedded native CUDA code. Performance and output parity on a physical Pascal card are separate validation gates. For comparisons, hold the model, context, prompt, cache type, batch and sampling parameters constant. Start with text prompts and compare stock against T1 before measuring T2 and T3.

On the GTX 1070 Ti at 16K, preview 1 with T1 matched the reference token probabilities on a deterministic probe. The long reasoning workload decoded at 24.74 tokens/s, compared with 24.38 tokens/s for the reference. Both requests reached the same 1,536-token output limit. The fixed T2 candidate aborted during graph initialization with the SSD-backed expert cache. Disabling that cache isolated the problem: T2 loaded and generated 96 tokens at 6.02 tokens/s with CPU experts. That bypass was a diagnostic run with a different token budget and expert placement.

Preview 2 addresses the SSD cache error by preserving each repeated visit's routing boundary while sharing the physical expert bank and replacement policy. The dynamic executable also supports fixed depth by omitting `--loop-dynamic`.

## Dynamic candidate

The dynamic candidate adds `--loop-dynamic`. Start one worker with `--parallel 1`, the desired maximum `--loop-passes 2` or `3`, the matching sidecar and `--spec-type none`. This worker starts at T1. A request can set the top-level integer `loop_passes` from 1 to the configured maximum. Omitting it uses T1.

Changing depth keeps the model and experts resident. The worker clears its sequence state, retained prefixes, checkpoints, and graph caches before processing a prompt at the new depth. Consecutive requests at the same depth can reuse their compatible prefix. The dynamic worker reserves state for its configured maximum depth, so choose a lower maximum or a fixed profile when GPU memory matters. With a T3 bundle, a T2 request uses the first bridge transition from that bundle.

Example request for `POST /v1/chat/completions`.

```json
{
  "model": "qwen4-unsloth",
  "messages": [{"role": "user", "content": "Solve the planning problem."}],
  "loop_passes": 2
}
```
