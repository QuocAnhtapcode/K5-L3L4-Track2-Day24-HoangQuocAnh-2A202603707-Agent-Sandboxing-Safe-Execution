FROM node@sha256:8aab0e10f343ab58893adc2250a47ec2bd1d3bf0d255e2d971a3045abbaea4e1
RUN apt-get update \
    && apt-get install -y --no-install-recommends bubblewrap socat ripgrep python3 ca-certificates \
    && npm install --global --no-audit --no-fund @anthropic-ai/sandbox-runtime@0.0.83 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*
