"""Run the one-prompt baseline against the endpoint.

Sets HF_BASE_URL to the endpoint and HF_TOKEN to HF_GPU_TOKEN for this process
only (the token never appears on a command line), then runs
evaluation/generate_and_execute_baseline_one_prompt.py with the given arguments:

    python3 evaluation/hf_endpoint/run_baseline_on_endpoint.py --version 3 \
        --model zai-org/GLM-4.7-Flash --max-tokens 65536 --workers 5 --queries ...
"""
import os
import runpy
import sys

from huggingface_hub import get_inference_endpoint

from common import DEFAULT_NAME, ROOT, gpu_token

name = os.environ.get("HF_ENDPOINT_NAME", DEFAULT_NAME)
token = gpu_token()
endpoint = get_inference_endpoint(name, token=token)
if endpoint.status != "running":
    raise SystemExit(f"Endpoint {name} is {endpoint.status}: run resume_endpoint.py first.")

os.environ["HF_BASE_URL"] = endpoint.url.rstrip("/") + "/v1"
os.environ["HF_TOKEN"] = token                             # load_dotenv in the runner keeps it
print("Endpoint:", os.environ["HF_BASE_URL"], flush=True)

runner = ROOT / "evaluation" / "generate_and_execute_baseline_one_prompt.py"
sys.argv = [str(runner)] + sys.argv[1:]
sys.path.insert(0, str(runner.parent))
runpy.run_path(str(runner), run_name="__main__")
