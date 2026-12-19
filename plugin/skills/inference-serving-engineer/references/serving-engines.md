# Serving Engines

Engines change quickly. Treat names and features below as a starting map and check each project's current documentation and release notes before deciding.

## Engine families

| Engine | Strengths | Watch for |
|--------|-----------|-----------|
| vLLM | Continuous batching, PagedAttention, prefix caching, broad model support, OpenAI-compatible API | Fast-moving; test upgrades |
| SGLang | Efficient scheduling, prefix reuse (RadixAttention), structured generation | Smaller ecosystem than the largest engines |
| TensorRT-LLM | High performance on NVIDIA GPUs, quantization kernels | Build step per model and GPU; tied to NVIDIA |
| Text Generation Inference | Production features, quantization support | Check license and maintenance status |
| llama.cpp and similar | CPU and small GPU, quantized GGUF models, edge and desktop | Lower peak throughput for large batches |
| Triton Inference Server | Multi-model, multi-framework serving, ensembles, dynamic batching | More setup; pairs with TensorRT-LLM or vLLM backends |
| ONNX Runtime, TensorRT | Non-LLM models: vision, embedding, rerankers | Export and operator support limits |
| Managed endpoints | No ops; per-token or per-hour billing | Cost at scale; data handling terms; less control |

## Decision guide

| Situation | Start with |
|-----------|-----------|
| General LLM serving, many models, fast iteration | vLLM or SGLang |
| Highest NVIDIA throughput, stable model, team can maintain builds | TensorRT-LLM |
| Prefix-heavy workloads (long shared system prompts, agents) | Engine with strong prefix caching |
| Small models on CPU or laptops | llama.cpp style runtime |
| Many small models and pipelines | Triton or a service per model |
| Low volume or spiky | Managed endpoint or serverless GPU |
| Strict data residency | Self-host in your region |

Benchmark two candidates on your traffic before committing.

## Minimal setup example

```bash
# vLLM OpenAI-compatible server (check flags against the installed version)
vllm serve my-org/my-model \
  --dtype auto \
  --max-model-len 16384 \
  --gpu-memory-utilization 0.90 \
  --enable-prefix-caching \
  --port 8000
```

```python
from openai import OpenAI
client = OpenAI(base_url="http://localhost:8000/v1", api_key="local")
resp = client.chat.completions.create(
    model="my-org/my-model",
    messages=[{"role": "user", "content": "Summarize: ..."}],
    max_tokens=300, stream=True)
```

Use the gateway (see `llm-gateway-engineer`) in front: auth, rate limits, retries, routing and fallback.

## Parallelism

| Type | Splits | Use |
|------|--------|-----|
| Tensor parallel | Each layer across GPUs | Model too big for one GPU; needs fast interconnect |
| Pipeline parallel | Layers across GPUs or nodes | Very large models; adds latency |
| Data parallel (replicas) | Whole model copies | Scale throughput |
| Expert parallel | Mixture-of-experts experts across GPUs | MoE models |

Prefer the smallest tensor-parallel degree that fits memory, then add replicas for throughput. Cross-node tensor parallel is usually slow without very fast networking.

## Features to check

- OpenAI-compatible or native API, streaming, cancellation
- Structured output and JSON schema constrained decoding
- Tool call parsing for your model family
- LoRA adapter serving (many fine-tunes on one base model)
- Prefix caching and chunked prefill
- Speculative decoding
- Quantization formats supported
- Metrics endpoint (Prometheus) and tracing
- Multi-model hosting and model swapping
- Request priority and preemption

## Prefill and decode

Generation has two phases. **Prefill** processes the prompt in parallel (compute-bound; sets TTFT). **Decode** generates one token at a time (memory-bandwidth-bound; sets TPOT). Long prompts hurt TTFT and can block decode for others unless the engine uses chunked prefill. Some deployments split prefill and decode onto different machines (disaggregation) for large scale.

## Multi-model and adapters

- Many fine-tunes of one base model: serve the base once and load LoRA adapters per request.
- Different base models: separate replicas, or a router in the gateway.
- Small helper models (embedding, reranker, classifier) are cheap; run them on separate small GPUs or CPU where fast enough.

## Hardening

| Control | Practice |
|---------|----------|
| Auth | Put the server behind the gateway; no public port |
| Limits | Max input tokens, max output tokens, request timeout, per-key rate limit |
| Isolation | Separate tenants' traffic or ensure cache keys include tenant where the engine shares prefix caches |
| Supply chain | Pin images and weights by hash; scan; verify model file formats (prefer safetensors) |
| Secrets | Keep tokens out of command lines and logs |
| Updates | Canary new engine versions with the eval suite |
