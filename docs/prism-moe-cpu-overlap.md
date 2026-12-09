# Experimental MoE CPU/GPU overlap on Pascal

The host-resident expert tier and CPU expert execution are separate features. `--moe-host-resident-mib` keeps ranked weight rows in pinned host memory and lets CUDA upload them when needed. `--moe-cpu-overlap` opts into CPU execution for one eligible, routed expert in a single-token Qwen4 decode step. It requires the GPU expert cache, a valid STRP profile, and a nonzero budget for the pinned tier.

Append these options to an existing Qwen4 launch command with `--cpu-moe` and a configured `--moe-cache-mib`.

```powershell
--moe-expert-profile .\coding.strp --moe-host-resident-mib 1024 --moe-cpu-overlap
```

The router can select an expert that is already pinned in RAM but missing from the GPU cache. The CPU computes its gate, up and down projections while CUDA proceeds with the layer. The scheduler binds the result to that invocation’s down projection and writes it before weighted reduction. The prototype uses an existing GPU-cache lane as a placeholder, so the CUDA side still executes work for that lane. Unsupported tensors, microbatches with multiple tokens, empty host tiers and custom evaluation callbacks keep the stock path. CPU and CUDA kernels may round differently.

Compare on and off on the same binary and with the same ranking, GPU/host budgets, GGUF, context and prompt order. Look for `CPU/GPU overlap computed` in the server log. The count verifies CPU work independently of the flag or throughput. A gain in prefill requires improvements to the separate bulk expert path.

On Blueworker with a GTX 1070 Ti at 32K, the 48191045195 candidate reproduced the reference throughput with the incumbent settings. With a 1,024 MiB pinned tier and a warm 11,525-token prompt, option-on measured 461.2 tok/s of prefill and 22.57 tok/s of decode. Option-off measured 461.2 and 23.97 tok/s. The CPU completion counter stayed at zero in this build. [Windows Pascal artifact](https://github.com/n3me5is-git/pascal-inference-engines/actions/runs/48191045195)

Build 48198039579 binds the projection over the full graph. The same 32K comparison measured 478.0 tok/s of prefill and 23.95 tok/s of decode with the option on. Option-off measured 458.4 and 23.95 tok/s. The CPU completion counter stayed at zero. A shorter trial with 2,048 MiB each of GPU expert cache and pinned RAM also completed with zero reported CPU experts. Treat the option as an experimental code path and compare runtime counters before using it as a performance setting. [Full-graph Windows Pascal artifact](https://github.com/n3me5is-git/pascal-inference-engines/actions/runs/48198039579)

At a configured 96K, the same engine handled a warm 25,029-token text prompt at 113.5 tok/s of prefill with a 4,096 MiB GPU expert cache and 63 MiB of free VRAM after the request. `--moe-cache-mib 3328` raised prefill to 355.2 tok/s and left 753 MiB free. Adding `--moe-prefill-pipeline` gave 372.7 tok/s of prefill and 21.61 tok/s of decode. These are individual runs with dynamic vision configured, the projector idle, and 256 generated tokens.
