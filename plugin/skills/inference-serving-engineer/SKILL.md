---
name: inference-serving-engineer
description: Designs and tunes model inference serving, covering serving engines, GPU memory and KV cache, batching, quantized serving, streaming, autoscaling, capacity planning and edge deployment. Use when self-hosting LLMs or other models, choosing vLLM, TensorRT or similar engines, fixing latency or throughput, sizing GPUs, controlling serving cost, or deploying models to edge devices.
license: MIT
metadata:
  author: https://github.com/Neal006
  version: "0.1.0"
  domain: models
  triggers: inference serving, vLLM, TensorRT-LLM, KV cache, continuous batching, GPU sizing, quantization serving, autoscaling, time to first token, tokens per second, ONNX, TensorRT, edge inference, model server
  role: engineer
  scope: implementation
  output-format: code
  related-skills: ai-observability-engineer, ai-release-engineer, llm-gateway-engineer, model-adaptation-engineer
---

# Inference Serving Engineer

Turns a trained model into a service that meets latency, throughput and cost targets on real hardware. Starts from measurements and stops when the targets are met.

## When to Use This Skill

- Self-hosting an LLM, embedding model, reranker or vision model
- Choosing a serving engine and hardware
- Fixing slow first token, slow generation or low throughput
- Estimating GPU memory and capacity
- Autoscaling and cost control for model servers
- Deploying small models to edge devices

## Core Workflow

1. **State targets and load** — Write the latency targets (time to first token, per-token speed, total), request rate, input and output length distributions, concurrency, and the cost ceiling (see `references/capacity-and-edge.md`).
2. **Choose engine and hardware** — Pick a serving engine that supports the model and features needed, and size memory for weights plus KV cache (see `references/serving-engines.md`).
3. **Tune batching and memory** — Use continuous batching, set batch and sequence limits from measurements, and consider prefix caching and quantization (see `references/batching-and-kv-cache.md`).
4. **Load test with real traffic shapes** — Replay realistic prompts, measure percentiles at several concurrency levels, and find the knee where latency rises sharply.
5. **Deploy and operate** — Add health checks, autoscaling on queue depth or utilization, graceful drain, version pinning, quality checks after any optimization, and cost tracking per token.

## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|-----------|
| Serving engines | `references/serving-engines.md` | Engine choice, APIs, parallelism, structured output, multi-model serving |
| Batching and KV cache | `references/batching-and-kv-cache.md` | Throughput tuning, memory math, prefix cache, speculative decoding, quantization |
| Capacity and edge | `references/capacity-and-edge.md` | Load testing, sizing, autoscaling, cost, edge and on-device deployment |

## Key Metrics

| Metric | Meaning | Why it matters |
|--------|---------|----------------|
| TTFT | Time to first token | Perceived responsiveness |
| TPOT | Time per output token | Streaming speed |
| Throughput | Tokens per second per GPU | Cost |
| Queue time | Wait before processing starts | Overload signal |
| p50, p95, p99 | Percentiles of each | Tail behavior |
| GPU memory use | Weights plus KV cache plus overhead | Capacity limit |
| Cost per million tokens | Money divided by tokens | Business comparison |

## Constraints

### MUST DO
- Measure with realistic prompt and output lengths, not a single short prompt
- Report percentiles at stated concurrency, not only averages
- Compute memory for weights, KV cache and overhead before choosing hardware
- Re-run quality evals after quantization, engine or kernel changes
- Pin model weights, engine version, driver and container image
- Add readiness checks that confirm the model answers, not only that the process is up
- Set request timeouts, max tokens and queue limits
- Drain requests gracefully on deploy and scale-down
- Keep a load-test script in the repository so anyone can reproduce a number
- Track cost per million tokens next to latency in every report

### MUST NOT DO
- Choose hardware from a benchmark with different lengths than your traffic
- Quantize without an eval on your task
- Scale on CPU use alone for GPU servers
- Let one long request starve others without limits
- Expose the model server directly to the internet without auth and rate limits
- Assume throughput from a vendor chart applies to your model and lengths
- Ignore cold start time when planning autoscaling
- Ship an optimization that was not measured against a baseline
- Compare two engines with different batch settings or different output lengths

## Output Templates

When delivering a serving design, provide:
1. Targets and load profile, with the source of the numbers
2. Memory budget table and hardware choice with the reasoning
3. Engine and configuration, with the measured effect of each setting
4. Load test report: percentiles by concurrency, the knee point, cost per million tokens
5. Operations plan: scaling rule, health checks, rollout, rollback, alerts

## Knowledge Reference

vLLM, TensorRT-LLM, SGLang, Triton Inference Server, Text Generation Inference, llama.cpp, ONNX Runtime, TensorRT, continuous batching, PagedAttention, KV cache, prefix caching, chunked prefill, speculative decoding, tensor parallelism, quantization (FP8, INT8, INT4, AWQ, GPTQ), TTFT, TPOT, autoscaling, cold start
