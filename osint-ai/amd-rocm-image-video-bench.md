# 2-Second SDXL Images, 12-Second Wan2.1 Video, and the `protobuf` Bug That Broke T5 on `ROCm 10.2`

All four ungated `diffusers` image and video pipelines ran in native `bfloat16` on a single AMD Instinct MI300X (`191.7 GB` HBM3, `ROCm 10.2`, `torch 2.14.0+rocm10.2.0`), with `SDXL` rendering `1024×1024` frames in `2.02s` (`$0.0011` each) and `Wan2.1-T2V-1.3B` generating `33` frames at `832×480` in `11.95s` warm. Getting `LTX-Video` and `CogVideoX-5b` running required fixing a `protobuf` gencode mismatch (`7.36.1` vs `5.29.6`) that silently forced `transformers` onto the wrong tokenizer loader.

- **Public Repo:** [cygnus25/rocm-media-bench](https://github.com/cygnus25/rocm-media-bench)
- **Runbook:** AMD Developer Cloud $100 Credit & Runbook

## Results (`$1.99/GPU/hr`, Native `bfloat16`)

| Model | Type | Resolution / Frames | Load Time | Render Time | Peak VRAM | Est. Cost / Render | Outcome |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `stabilityai/stable-diffusion-xl-base-1.0` | Image | `1024×1024`, 30 steps | 8.3s | 2.02s warm (14.74s cold) | 10.02 GB | $0.0011 | Worked out of box |
| `Wan-AI/Wan2.1-T2V-1.3B-Diffusers` | Video | `832×480`, 33f, 25 steps | 15.3s | 11.95s warm (27.97s cold) | 24.11 GB | $0.0066 | Worked out of box (`torch.compile` OK) |
| `Lightricks/LTX-Video` | Video | `768×512`, 49f, 30 steps | 3.5s | 22.52s | 19.36 GB | $0.0124 | Worked after `protobuf 7.37.1` |
| `THUDM/CogVideoX-5b` | Video | 49f, 30 steps | 8.3s | 102.74s | 35.24 GB | $0.0568 | Worked after `protobuf 7.37.1` |

`xformers` was absent (`ModuleNotFoundError`), but PyTorch Flash SDPA (`flash_sdp_enabled() == True`) was active and `torch.compile` on `Wan2.1` succeeded in `42.5s` including compile warmup.

## Why `LTX-Video` and `CogVideoX-5b` Both Failed on Pass 1

Both pipelines use T5 text encoders backed by `spiece.model` and failed with the same traceback:

```text
Detected incompatible Protobuf Gencode/Runtime versions when loading sentencepiece_model.proto:
gencode 7.36.1 runtime 5.29.6. Runtime version cannot be older than the linked gencode version.
Falling back to TikToken extractor.
ValueError: Error parsing line b'\x0e' in .../tokenizer/spiece.model
```

- **Confirmed root cause:** `sentencepiece` was linked against protobuf gencode `7.36.1`, while the runtime inside `rocm/vllm:latest` stayed at `5.29.6`. That mismatch threw inside SentencePiece, triggering a broken fallback to TikToken on a binary `.model` file.
- **Wrong first guess:** Downgrading/pinning `protobuf>=5,<6` did not help (runtime still older than `7.36.1`).
- **Fix that worked:** `pip install -U protobuf` (`7.37.1`) inside an ephemeral `--rm` container immediately fixed both `LTX-Video` and `CogVideoX-5b`.

## Trade-Offs and Next Steps

Upgrading `protobuf` to `7.37.1` triggers resolver warnings with `vllm`'s `grpcio-reflection` and `opentelemetry-proto` pins inside `rocm/vllm:latest`. Keep video/image generation in its own `--rm` container rather than mutating a persistent LLM-serving image.

All 4 rendered clips (`.mp4`) and 3 PNG frames (`sdxl_cyber_soc_desk.png`, `sdxl_auckland_rain.png`, `sdxl_gpu_monolith.png`) are saved locally in `outputs/` and published in [cygnus25/rocm-media-bench](https://github.com/cygnus25/rocm-media-bench).