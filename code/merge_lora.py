"""Merge a QLoRA adapter into the base Llama-3.1-8B-Instruct weights without needing peft.
W' = W + (alpha / r) * B @ A, computed in float32 and stored back as bf16. The base weights are never modified.
Usage:  BASE_DIR=/path/to/Llama-3.1-8B-Instruct ADAPTER_DIR=/path/to/adapter OUT_DIR=/path/to/merged python merge_lora.py
Next:   convert_hf_to_gguf.py (llama.cpp) -> llama-quantize ... Q4_K_M -> ollama create
"""
import json, os, shutil
from pathlib import Path
import torch
from safetensors import safe_open
from safetensors.torch import save_file

BASE, AD, OUT = (Path(os.environ[k]) for k in ("BASE_DIR", "ADAPTER_DIR", "OUT_DIR"))
OUT.mkdir(parents=True, exist_ok=True)
cfg = json.loads((AD / "adapter_config.json").read_text())
scale = cfg["lora_alpha"] / cfg["r"]
dev = "cuda" if torch.cuda.is_available() else "cpu"

A, B = {}, {}
with safe_open(str(AD / "adapter_model.safetensors"), "pt") as f:
    for k in f.keys():
        name = k.replace("base_model.model.", "", 1)
        if ".lora_A." in name:
            A[name.replace(".lora_A.weight", ".weight")] = f.get_tensor(k)
        elif ".lora_B." in name:
            B[name.replace(".lora_B.weight", ".weight")] = f.get_tensor(k)
assert A.keys() == B.keys() and len(A) == 224, (len(A), len(B))   # 7 projections x 32 layers

used = 0
for shard in sorted(BASE.glob("model-*.safetensors")):
    out = {}
    with safe_open(str(shard), "pt") as f:
        for k in f.keys():
            w = f.get_tensor(k)
            if k in A:
                w = (w.to(dev, torch.float32) + (B[k].to(dev, torch.float32) @ A[k].to(dev, torch.float32)) * scale).to(torch.bfloat16).cpu()
                used += 1
            out[k] = w.contiguous()
    save_file(out, str(OUT / shard.name), metadata={"format": "pt"})
    print("wrote", shard.name, flush=True)
assert used == len(A), (used, len(A))
for p in BASE.iterdir():                                   # copy config + tokenizer files
    if p.suffix != ".safetensors" and not p.is_dir():
        shutil.copy2(p, OUT / p.name)
print("merged", used, "weights; scale", scale, "device", dev)
