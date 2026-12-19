# Batching and KV Cache

GPU memory decides how many requests run at once. Batching decides how well the GPU is used. Together they set throughput and cost.

## Memory budget

GPU memory holds:

1. **Weights**: parameters times bytes per parameter.
2. **KV cache**: stored attention keys and values for every token of every active request.
3. **Activations and overhead**: workspace, CUDA context, fragmentation.

### Weights

| Precision | Bytes per parameter | 8B model | 70B model |
|-----------|--------------------|----------|-----------|
| FP16 or BF16 | 2 | about 16 GB | about 140 GB |
| FP8 or INT8 | 1 | about 8 GB | about 70 GB |
| 4-bit (INT4, AWQ, GPTQ) | about 0.5 | about 4 to 5 GB | about 35 to 40 GB |

### KV cache per token

Formula for standard attention:

```text
kv_bytes_per_token = 2 * n_layers * n_kv_heads * head_dim * bytes_per_element
```

The 2 is for keys and values. Example (illustrative): 32 layers, 8 KV heads, head dim 128, FP16 (2 bytes):

```text
2 * 32 * 8 * 128 * 2 = 131,072 bytes = 128 KiB per token
```

For 20,000 tokens in flight (for example 20 requests of 1,000 tokens): 20,000 times 128 KiB is about 2.5 GiB. For 100 requests of 8,000 tokens (800,000 tokens): about 100 GiB, which needs many GPUs or a smaller cache per request. Grouped-query attention (fewer KV heads) and cache quantization reduce this a lot. Read the model config for exact numbers.

### Capacity rule of thumb

```text
kv_budget = gpu_memory * gpu_memory_utilization - weights - overhead
max_tokens_in_flight = kv_budget / kv_bytes_per_token
max_concurrent ≈ max_tokens_in_flight / avg_tokens_per_request
```

Use the average of (input plus output) tokens per request, then verify under load, because real lengths vary.

```python
def concurrency_estimate(gpu_gb, util, weights_gb, overhead_gb, kv_bytes_per_token, avg_tokens):
    kv_gb = gpu_gb * util - weights_gb - overhead_gb
    if kv_gb <= 0:
        return 0
    return int(kv_gb * 1024**3 / kv_bytes_per_token / avg_tokens)
```

## Continuous batching

Older static batching waits for a whole batch to finish. Continuous (in-flight) batching adds and removes requests at every decoding step, which keeps the GPU busy and raises throughput. Modern engines do this by default. Tune:

| Setting | Effect |
|---------|--------|
| Max concurrent sequences | Higher: throughput up, per-request latency up |
| Max batched tokens per step | Higher: better GPU use, longer steps |
| Max model length | Lower: more concurrency; must cover real prompts |
| Scheduling policy and priority | Protect interactive traffic from batch jobs |

The throughput versus latency curve has a knee: past some concurrency, latency climbs faster than throughput. Operate below it for interactive traffic. Run offline jobs on separate replicas at higher batch sizes.

## PagedAttention and fragmentation

Paged KV cache stores keys and values in fixed blocks, so memory is not wasted on unused context length. This is why modern engines fit more requests than naive allocation. Watch for preemption: if memory runs out, the engine pauses or recomputes requests, and latency spikes. Alert on preemption counts.

## Prefix caching

Requests that start with the same tokens (system prompt, tool specs, document) can reuse the cached KV for that prefix, skipping prefill.

| Practice | Effect |
|----------|--------|
| Keep stable text first, variable text last | Longer shared prefix |
| Avoid timestamps or ids in the prefix | Prevents misses |
| Route requests with the same prefix to the same replica | Better hit rate |
| Include tenant isolation | Prevents cross-tenant reuse risks if caches are shared |
| Monitor hit rate | Low rate means wasted effort or a prompt problem |

Prefix caching helps most for agents and RAG with long shared context.

## Chunked prefill

Split long prompts into chunks and interleave them with decode steps. This protects the speed of ongoing generations when a long prompt arrives. Enable it when the traffic mixes long and short prompts.

## Speculative decoding

A small draft model (or a built-in drafting method) proposes several tokens; the main model verifies them in one pass. Output quality stays the same if implemented correctly. Gains depend on how often drafts are accepted; they are best at low concurrency and on predictable text, and smaller at high load. Measure on your traffic.

## Quantization

| Target | Options | Effect |
|--------|---------|--------|
| Weights | FP8, INT8, INT4 (AWQ, GPTQ and similar) | Less memory, often faster decode |
| KV cache | FP8 or INT8 cache | More concurrent tokens; small quality risk |
| Activations | FP8 on supported GPUs | Faster compute |

Rules: evaluate on your task and your hardest slices (long context, math, code, rare languages), compare against the unquantized baseline, and record the result. Some tasks tolerate 4-bit; some break. Hardware support matters: FP8 needs recent GPUs.

## Tuning loop

1. Baseline: default settings, realistic load, record TTFT, TPOT, throughput, memory.
2. Change one setting at a time (max length, batch limits, prefix cache, quantization, parallelism).
3. Re-measure and keep a table of the effects.
4. Run the quality eval after any change that can affect outputs.
5. Stop when targets are met with margin; stop tuning for gains smaller than the noise.

## Common problems

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| Out of memory at startup | Weights plus cache exceed memory | Lower max length, cache size or utilization; quantize; add GPUs |
| TTFT spikes | Long prompts blocking, queueing | Chunked prefill; separate long-prompt traffic; add replicas |
| Slow tokens under load | Batch too large | Lower concurrency; add replicas |
| Throughput lower than expected | Small batches, CPU bottleneck, tokenizer or network overhead | Profile; increase concurrency; check CPU use |
| Quality drop after optimization | Aggressive quantization or kernel bug | Run evals; revert; try milder settings |
| Latency spikes at intervals | Preemption or garbage collection | Check engine metrics; adjust memory limits |
