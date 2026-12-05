"""Resume a paused endpoint, wait until it is running and print the base URL (billing restarts)."""
import argparse

from huggingface_hub import get_inference_endpoint

from common import DEFAULT_NAME, gpu_token

p = argparse.ArgumentParser()
p.add_argument("--name", default=DEFAULT_NAME)
args = p.parse_args()

endpoint = get_inference_endpoint(args.name, token=gpu_token()).resume()
endpoint.wait(timeout=3600, refresh_every=30)
print(endpoint.name, "->", endpoint.status, "| Base URL:", endpoint.url.rstrip("/") + "/v1")
