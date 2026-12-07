# Qwen4-35B-A3B recurrent-depth preview

This Windows candidate uses CUDA 12.4.1 and native Pascal `sm_61` kernels. It builds on the [PrismML Pascal 0.1.1 patch series](https://github.com/n3me5is-git/pascal-inference-engines/releases/tag/prism-qwen4-pascal-v0.1.1), at upstream revision `f70247610e588c7f843349f769c9a6fe7f683695`.

The model shares its weights and MoE experts across passes. Each extra pass has its own KV, QSA indexer, and GDN state. The experimental bridge stays on CPU. The normal depth, `--loop-passes 1`, uses the stock graph.

For T2, launch the same Qwen4 GGUF and add these arguments to the server command.

```powershell
--loop-passes 2 --loop-adapter '.\default_t2\loop_adapter_mlx.safetensors' --spec-type none
```

For T3, use `--loop-passes 3` and the matching sidecar from `default_t3`. Each directory contains a `loop_adapter_mlx.safetensors` file and its same-stem JSON. Obtain the MIT-licensed v2.2 bundles from the [pinned adapter revision](https://huggingface.co/sliderforthewin/Looped-Qwen4-35B-A3B/tree/b824030/sushi). The release ZIP contains the engine, runtime libraries and checksums. Model and adapter weights are separate downloads.

Depth is selected at model load. Use one fixed depth per worker and test the optional passes with speculative decoding disabled. The hosted runner checks compilation, CLI options, and embedded native CUDA code. Performance and output parity on a physical Pascal card are separate validation gates. For comparisons, hold the model, context, prompt, cache type, batch and sampling parameters constant. Start with text prompts and compare stock against T1 before measuring T2 and T3.
