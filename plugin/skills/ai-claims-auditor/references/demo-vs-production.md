# Demo versus Production

A demo shows what the system can do. Production tests what it does on the worst ten percent of inputs, every day, at scale, with adversaries and drift. Audit the gap explicitly.

## Gap checklist

| Dimension | Demo condition | Production condition | Ask |
|-----------|----------------|----------------------|-----|
| Inputs | Hand-picked, clean, short | Messy, long, multilingual, adversarial | Was the eval drawn from real logs? |
| Volume | A few runs | Millions; rare failures appear | What is the failure rate per thousand, and the cost of one? |
| Latency | Single user, warm | Concurrency, cold starts, rate limits | Was it load tested at peak? |
| Cost | Ignored | Per request, per month | Was cost measured on real token counts? |
| State | Fresh | Long sessions, stale caches, memory | Did tests include long conversations? |
| Dependencies | Mocked or stable | Provider changes, tool errors | What happens when a tool fails? |
| Users | Builders | Novices, experts, abusers | Did unrelated users test it? |
| Time | One day | Months of drift | Is there monitoring and a re-eval schedule? |
| Humans | Operator guides the run | No operator | Does it work without a person nudging it? |

## Questions for a launch review

1. What is the eval set, how was it sampled, and when?
2. What is the error rate on the hardest 10% of inputs, not only on average?
3. What does the system do when it is unsure or wrong? Show three live examples of failure.
4. What are the limits (rate, cost, tokens) and what stops a runaway?
5. What is the rollback, and how fast is it?
6. Who is paged, for which signal, with what runbook?
7. What will we measure in the first week, and what result makes us roll back?
8. Which claim in the deck is measured, which is estimated, and which is hoped for?

## Online metrics traps

| Trap | Description | Counter |
|------|-------------|---------|
| Novelty effect | Engagement spikes then falls | Run the test for weeks; check retention |
| Selection into treatment | Opt-in users differ from others | Randomize assignment |
| Metric gaming | Users or the system optimize the proxy | Add a guardrail metric and spot-check outputs |
| Survivorship | Only successful sessions are counted | Include abandoned and escalated sessions |
| Feedback bias | Thumbs only from extremes | Sample neutral cases for review |
| Confounded rollout | Release coincides with a campaign or a seasonal peak | Use a concurrent control |

## Pilot design

- Limit the audience, keep a human check on a sample, and log everything.
- Define stop conditions in advance: safety incident, error-rate threshold, cost cap.
- Compare with a control group on the primary and guardrail metrics.
- Review a random sample of outputs weekly, not only flagged ones.

## Vendor and research claims

| Check | Question |
|-------|----------|
| Task match | Is their task close to yours in input type, length and domain? |
| Setup | Prompts, tools, retries and best-of-n: what budget did they use? |
| Data | Public benchmark or private? Contamination risk? |
| Recency | Which model snapshot? Has it changed since? |
| Independence | Who ran it? Is a third-party replication available? |
| Your numbers | Run your own eval; use theirs only to shortlist |

## Safe wording

| Weak claim | Safer claim |
|------------|-------------|
| "The model is 95% accurate" | "On 400 real tickets from March, exact match was 91% (CI 88 to 94); not yet tested on non-English tickets" |
| "It reduces cost by half" | "Cost per resolved ticket fell from $X to $Y in a four-week test with a control group; excludes review time" |
| "It is safe" | "Zero policy violations in 2,000 adversarial prompts; the rate is below 0.15% with 95% confidence" |

The last example uses the rule of three: zero events in n trials gives an upper bound near 3/n.

## Verdict language

- **Supported**: the evidence matches the claim and the claim matches the decision.
- **Partly supported**: true in a narrower setting; state the setting.
- **Unsupported**: the evidence does not bear on the claim; say what would.

## Ten questions to ask about any demo

1. Who chose the inputs, and were they chosen before or after the system was tuned?
2. How many inputs were shown, and how many were tried and left out?
3. Is the demo run live, or replayed from a saved good run?
4. Does it use the real data sources, or a cleaned copy?
5. What happens on the input that the audience did not suggest?
6. What is the latency and cost of one run at normal load, not on an idle machine?
7. Which part is done by a person behind the scenes?
8. What does the system do when it is wrong, and who finds out?
9. Which model version and prompt version ran, and are they the ones that will ship?
10. What would the same run score on the non-AI baseline?
