"""Send one chat message to the endpoint with the OpenAI client and print the answer."""
import argparse

from huggingface_hub import get_inference_endpoint
from openai import OpenAI

from common import DEFAULT_NAME, gpu_token

p = argparse.ArgumentParser()
p.add_argument("--name", default=DEFAULT_NAME)
args = p.parse_args()

token = gpu_token()
endpoint = get_inference_endpoint(args.name, token=token)
base_url = endpoint.url.rstrip("/") + "/v1"
client = OpenAI(base_url=base_url, api_key=token)          # the HF token authenticates the call

model = client.models.list().data[0].id                    # served model name
reply = client.chat.completions.create(
    model=model,
    messages=[{"role": "user", "content": "Write a pandas one-liner that counts rows of df where df.a > 3."}],
    max_tokens=4000,
    temperature=0,
)
msg = reply.choices[0].message
print("Base URL:", base_url, "| model:", model)
print("Thinking chars:", len(getattr(msg, "reasoning_content", None) or getattr(msg, "reasoning", None) or ""))
print("Answer:", msg.content)
