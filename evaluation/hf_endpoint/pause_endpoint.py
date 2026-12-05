"""Pause the endpoint: no replica runs, nothing is billed. Resume with resume_endpoint.py."""
import argparse

from huggingface_hub import get_inference_endpoint

from common import DEFAULT_NAME, gpu_token

p = argparse.ArgumentParser()
p.add_argument("--name", default=DEFAULT_NAME)
args = p.parse_args()

endpoint = get_inference_endpoint(args.name, token=gpu_token()).pause()
print(endpoint.name, "->", endpoint.status)
