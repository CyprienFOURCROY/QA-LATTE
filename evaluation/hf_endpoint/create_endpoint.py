"""Create a Hugging Face Inference Endpoint serving a model with vLLM.

Without --create it only prints the configuration and the live hourly price.
With --create it creates the endpoint, waits until it is running and prints
the OpenAI-compatible base URL (ending in /v1).

    python3 evaluation/hf_endpoint/create_endpoint.py            # show config + price
    python3 evaluation/hf_endpoint/create_endpoint.py --create   # create (billed while running)
"""
import argparse
import json

import requests
from huggingface_hub import HfApi

from common import DEFAULT_NAME, gpu_token

p = argparse.ArgumentParser()
p.add_argument("--create", action="store_true", help="Really create the endpoint (otherwise: dry run).")
p.add_argument("--name", default=DEFAULT_NAME)
p.add_argument("--model", default="zai-org/GLM-4.7-Flash")
p.add_argument("--revision", default="7dd20894a642a0aa287e9827cb1a1f7f91386b67")  # pinned commit
p.add_argument("--max-model-len", default="131072")       # context: prompt + answer
p.add_argument("--vllm-image", default="vllm/vllm-openai:v0.35.0")  # latest stable vLLM, 2026-12-09
p.add_argument("--reasoning-parser", default="glm45", help="vLLM reasoning parser; '' for models that do not think")
p.add_argument("--gpu-memory-utilization", default="0.9")  # share of GPU memory for weights + KV cache
args = p.parse_args()

token = gpu_token()
api = HfApi(token=token)
namespace = api.whoami()["name"]                           # personal account

config = dict(
    name=args.name,
    repository=args.model,
    revision=args.revision,
    namespace=namespace,
    framework="pytorch",
    task="text-generation",
    accelerator="gpu",
    vendor="aws",                                          # AWS, us-east-1
    region="us-east-1",
    instance_type="nvidia-a100",                           # 1x NVIDIA A100 80GB
    instance_size="x1",
    type="authenticated",                                  # "protected": callers need an HF token
    min_replica=0,                                         # scale to zero ...
    max_replica=1,
    scale_to_zero_timeout=15,                              # ... after 15 min without requests
    custom_image={"vLLM": {"url": args.vllm_image, "port": 8000, "healthRoute": "/health"}},
    container_args=[                                       # vLLM engine arguments
        "--max-model-len", args.max_model_len,
        "--dtype", "bfloat16",                             # BF16, no quantization
        "--served-model-name", args.model,                 # clients send the repo id as model name
        "--gpu-memory-utilization", args.gpu_memory_utilization,
    ] + (["--reasoning-parser", args.reasoning_parser] if args.reasoning_parser else []),  # thinking in its own field
)

# Live price of the chosen hardware for this account
compute = requests.get(f"https://api.endpoints.huggingface.cloud/v2/compute/{namespace}",
                       headers={"Authorization": f"Bearer {token}"}, timeout=60).json()["computes"]
hw = next(c for c in compute if c["instanceType"] == config["instance_type"] and c["instanceSize"] == config["instance_size"])

print(json.dumps(config, indent=2))
print(f"Hardware: {hw['numAccelerators']}x {hw['architecture']} {hw['gpuMemoryGb']} GB, "
      f"{hw['numCpus']} vCPU, {hw['memoryGb']:.0f} GB RAM; quota {hw.get('quota')}")
print(f"Price: ${hw['pricePerHour']:.2f} per hour while running (billed per minute; $0 when paused or scaled to zero)")

if not args.create:
    print("Dry run: nothing created. Add --create to create it.")
    raise SystemExit(0)

endpoint = api.create_inference_endpoint(**config, token=token)  # token kept by the returned object for wait()
print(f"Created {endpoint.name}, waiting until it is running (model download + load) ...")
endpoint.wait(timeout=3600, refresh_every=30)              # raises if it fails or times out
print("Base URL:", endpoint.url.rstrip("/") + "/v1")
