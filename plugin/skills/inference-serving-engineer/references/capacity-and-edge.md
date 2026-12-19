# Capacity and Edge

## Load profile

Collect from production logs or a pilot:

| Field | Example |
|-------|---------|
| Request rate | Average 4 per second, peak 15 |
| Input length | Median 900 tokens, p95 6,000 |
| Output length | Median 250, p95 900 |
| Concurrency at peak | 40 active requests |
| Prefix share | 70% of input tokens are a shared system prompt |
| Mix | 80% interactive, 20% batch |
| Targets | TTFT p95 under 1.5 s; TPOT p95 under 40 ms |

If you have no data, run a pilot with the managed API first and log lengths.

## Load testing

Use a tool that replays real prompts with a controlled arrival pattern (open loop: requests arrive on a schedule regardless of completion, which reveals queueing). Closed-loop tests with fixed concurrency hide overload.

```text
for concurrency in [1, 4, 8, 16, 32, 64]:
    run 5 minutes with real prompt mix
    record TTFT p50/p95/p99, TPOT p50/p95, throughput (tokens/s), errors, GPU memory, preemptions
plot latency versus throughput; mark the knee; choose operating point at 60-70% of the knee
```

Warm up first; exclude warm-up from results. Test streaming and non-streaming. Repeat on a different day to check variance.

## Capacity formula

```text
replicas = ceil( peak_tokens_per_second_needed / (tokens_per_second_per_replica_at_target_latency * 0.7) ) + 1 spare
```

Where tokens per second per replica comes from your load test at the target latency, and 0.7 leaves headroom. Add one spare replica for failure and deploys.

Cost per million tokens:

```text
cost_per_M_tokens = (gpu_hourly_cost * gpus_per_replica) / (tokens_per_second_per_replica * 3600) * 1,000,000
```

Use sustained utilization, not peak, for monthly cost. Compare with the managed API price per million tokens; self-hosting pays off with steady high utilization, data control needs, or custom models.

## Autoscaling

| Signal | Use |
|--------|-----|
| Queue depth or waiting requests | Best trigger; reacts before latency rises |
| Concurrent requests per replica | Good, simple |
| GPU utilization | Weak: GPUs can be "busy" at any load |
| Latency percentiles | Lagging; use as a guard |

Practices:

- Scale up fast, scale down slowly (use a long cool-down).
- Model load takes minutes: keep a minimum number of warm replicas; use pre-pulled images and fast weight storage; consider scheduled scaling for known peaks.
- Drain: stop sending new requests, finish in-flight ones, then terminate.
- Cap maximum replicas to cap cost; alert when at the cap.
- Test scale-up and scale-down under load, including the failure case when no GPU is available.

## Reliability

- Readiness probe: run a tiny generation, not only a port check.
- Liveness: restart on a hung engine (no tokens produced for a set time).
- Multiple zones where possible; spread replicas.
- Fallback in the gateway: another replica pool, another model or a managed API.
- Alerts: error rate, p95 TTFT, queue depth, preemptions, GPU errors, out-of-memory restarts.
- Deploy with canary: send 5% of traffic, compare latency, errors and eval scores, then widen.

## Cost levers (in order of usual payoff)

1. Right-size the model; use a smaller model where evals allow (see `llm-gateway-engineer` routing).
2. Shorten prompts; cache prefixes.
3. Quantize (after evals).
4. Raise utilization: batch offline work onto idle capacity.
5. Use cheaper GPUs where the model fits.
6. Use spot or preemptible instances for batch and tolerant workloads.
7. Cache responses where safe.

## Edge and on-device

Edge deployment trades model size for locality, privacy, offline use and latency.

| Concern | Guidance |
|---------|----------|
| Choose the model | Start from the smallest model that passes your eval; distill or fine-tune a small model for the narrow task |
| Quantize | INT8 or 4-bit; verify accuracy on target data |
| Runtime | ONNX Runtime, TensorRT (NVIDIA Jetson), Core ML (Apple), TFLite or ExecuTorch (mobile), llama.cpp style runtimes for LLMs |
| Export | Check operator support; test exported output against the original on a validation set (tolerance limits) |
| Memory | Weights plus runtime plus app; leave headroom; avoid swapping |
| Power and heat | Measure sustained latency, not the first run; throttling changes numbers |
| Pre and post-processing | Often dominates latency for vision; profile the whole pipeline |
| Updates | Signed model files, versioned, staged rollout, rollback; check compatibility with the app |
| Privacy | Keep data on the device when that is the goal; log only aggregates; do not upload raw inputs without consent |
| Fallback | Cloud fallback for hard cases, with consent and clear rules |

### Edge benchmark table (fill from your device)

| Model | Format | Size MB | Latency p50 ms | p95 ms | Memory MB | Accuracy on eval | Power W |
|-------|--------|---------|----------------|--------|-----------|------------------|---------|
| baseline FP32 | ONNX | | | | | | |
| INT8 | ONNX | | | | | | |
| INT8 | TensorRT | | | | | | |

Report on the real device at steady state. Cross-check with the cloud model on the same eval set to keep a quality reference.

## Review checklist

- [ ] Targets and load profile written with sources
- [ ] Memory table for weights, cache and overhead
- [ ] Load test at several concurrency levels with real lengths
- [ ] Knee point found; operating point set with margin
- [ ] Quality eval run on the final configuration
- [ ] Autoscaling tested, including cold start time
- [ ] Alerts, runbook and rollback ready
- [ ] Cost per million tokens computed and compared with the managed option
