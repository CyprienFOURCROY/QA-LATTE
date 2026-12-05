# OpenHands agent image for QA-LATTE (CoReLaTTe).
#
# The vendored OpenHands SDK 1.68.0 (openhands-sdk + openhands-tools, PyPI
# sdists, unmodified) plus the data stack of the gold pipeline. The agent
# process runs inside this container, so every command the model runs
# (Terminal tool) and every file it writes (FileEditor tool) stays in the
# container; only /workspace (the query's tables) and /output are mounted.
#
# Build from the repo root:
#   docker build -t openhands_qa_latte-image src/model/OpenHands
FROM python:3.13-slim

# tmux: the Terminal tool's default backend (it falls back to plain
# subprocesses without it).
RUN apt-get update \
    && apt-get install -y --no-install-recommends tmux \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

COPY openhands_sdk-1.68.0 /opt/openhands/openhands_sdk-1.68.0
COPY openhands_tools-1.68.0 /opt/openhands/openhands_tools-1.68.0

# pandas and numpy pinned to the versions of the gold pipeline (requirements.txt).
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir \
        /opt/openhands/openhands_sdk-1.68.0 \
        /opt/openhands/openhands_tools-1.68.0 \
        pandas==2.3.3 numpy==2.3.3

WORKDIR /workspace
CMD ["/bin/bash"]
