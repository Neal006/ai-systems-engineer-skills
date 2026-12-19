#!/usr/bin/env python3
"""aisecheck: small, dependency-free checks for AI system repositories.

Subcommands:
  scan         inventory of model calls, prompts, tools, retrieval, evals, MCP
  check        static checks: secrets, model pins, call bounds, eval artifacts,
               baseline files, inline prompts
  compare      paired bootstrap comparison of two per-case result files (JSONL)
  sample-size  cases needed to detect a difference between two pass rates

It reads files under --path and prints to stdout. It writes nothing, makes no
network calls and never runs repository code. Findings are hints for a reviewer,
not proof.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import fnmatch
import json
import math
import os
from pathlib import Path
import random
import re
from statistics import NormalDist
import sys

__version__ = "0.1.0"

SKIP_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    "dist",
    "build",
    ".mypy_cache",
    ".pytest_cache",
    ".tox",
    "site-packages",
    ".idea",
    ".vscode",
}
TEXT_EXT = {
    ".py",
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".json",
    ".jsonl",
    ".yaml",
    ".yml",
    ".toml",
    ".md",
    ".txt",
    ".env",
    ".cfg",
    ".ini",
    ".sh",
    ".j2",
}
MAX_BYTES = 1_000_000
SEVERITY_ORDER = {"info": 0, "warning": 1, "error": 2}
ALL_CHECKS = [
    "secrets",
    "model-pins",
    "llm-call-bounds",
    "eval-artifacts",
    "baseline-valid",
    "prompt-inline",
]


# --------------------------------------------------------------------------
# File helpers
# --------------------------------------------------------------------------


def iter_files(root: Path, excludes: list[str]):
    """Yield text files under root, skipping vendor dirs, big files and excludes."""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            path = Path(dirpath) / name
            rel = path.relative_to(root).as_posix()
            if any(fnmatch.fnmatch(rel, pat) for pat in excludes):
                continue
            if path.suffix.lower() not in TEXT_EXT and name not in {".env"}:
                continue
            yield path, rel


def read_text(path: Path) -> str | None:
    try:
        if path.stat().st_size > MAX_BYTES:
            return None
        data = path.read_bytes()
    except OSError:
        return None
    if b"\x00" in data:
        return None
    return data.decode("utf-8", errors="ignore")


def line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def call_args(text: str, open_paren_end: int, cap: int = 6000) -> str:
    """Return the text of a call's arguments, from just after '(' to its matching ')'.

    A simple scanner: it tracks quotes and parentheses. Good enough for hints.
    """
    depth, quote, i = 1, "", open_paren_end
    end = min(len(text), open_paren_end + cap)
    while i < end:
        ch = text[i]
        if quote:
            if ch == "\\":
                i += 2
                continue
            if ch == quote:
                quote = ""
        elif ch in ("'", '"'):
            quote = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return text[open_paren_end:i]
        i += 1
    return text[open_paren_end:end]


@dataclass
class Finding:
    severity: str
    rule: str
    path: str
    line: int
    message: str


# --------------------------------------------------------------------------
# Patterns
# --------------------------------------------------------------------------

_PEM = "-----BEGIN " + r"(?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----"
SECRET_PATTERNS = [
    ("provider-style API key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"), "error"),
    ("cloud access key id", re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "error"),
    ("private key block", re.compile(_PEM), "error"),
    (
        "hard-coded credential",
        re.compile(
            r"""(?ix)\b(?:api[_-]?key|secret|token|passwd|password)\b["']?\s*[:=]\s*["']([A-Za-z0-9_\-./+=]{16,})["']"""
        ),
        "warning",
    ),
]
PLACEHOLDER_WORDS = ("example", "your", "xxxx", "changeme", "placeholder", "dummy", "test", "fake", "sample")

MODEL_RE = re.compile(r"""\bmodel(?:_name|_id)?\b["']?\s*[:=]\s*["']([^"'\n]{3,80})["']""")
MODEL_FAMILIES = (
    "gpt-",
    "o1",
    "o3",
    "o4",
    "claude-",
    "gemini-",
    "command-",
    "mistral-",
    "llama",
    "text-embedding",
    "deepseek-",
    "qwen",
)
PIN_RE = re.compile(r"(\d{4}-\d{2}-\d{2}|\d{8}|@\d|-v\d|:\d)")

LLM_CALL_RE = re.compile(
    r"\.(?:chat\.completions\.create|messages\.create|messages\.stream|"
    r"responses\.create|completions\.create|generate_content)\s*\("
)
TOKEN_LIMIT_RE = re.compile(r"\bmax_(?:completion_|output_|new_)?tokens\b|\bmax_output_tokens\b")
CLIENT_TIMEOUT_RE = re.compile(r"(?:OpenAI|AsyncOpenAI|Anthropic|AsyncAnthropic|Client)\s*\([^)]*timeout", re.S)
LLM_IMPORT_RE = re.compile(
    r"^\s*(?:import|from)\s+(?:openai|anthropic|litellm|langchain\w*|llama_index|vllm|"
    r"google\.generativeai|google\.genai|cohere|mistralai|ollama)\b",
    re.M,
)
INLINE_PROMPT_RE = re.compile(r'("""|\'\'\')(.*?)\1', re.S)
PROMPT_HINTS = ("you are", "respond with", "answer the", "your task", "instructions:")

TOOL_HINTS = re.compile(r"""@mcp\.tool|@tool\b|["']input_schema["']|tools\s*=\s*\[""")
RETRIEVAL_HINTS = re.compile(
    r"\b(?:faiss|chromadb|pinecone|qdrant|weaviate|pgvector|lancedb|similarity_search|"
    r"embeddings?\.create|SentenceTransformer)\b",
    re.I,
)
MCP_HINTS = re.compile(r"\b(?:FastMCP|modelcontextprotocol|mcp\.server)\b")


def is_eval_path(rel: str) -> bool:
    parts = rel.lower().split("/")
    name = parts[-1]
    if any(p in {"evals", "eval", "evaluation", "evaluations"} for p in parts[:-1]):
        return True
    return bool(re.match(r"(?:eval[_.-]|.*[_.-]eval[_.-]|.*\.eval\.)", name))


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------


def check_secrets(files) -> list[Finding]:
    out = []
    for rel, text in files:
        for label, pat, sev in SECRET_PATTERNS:
            for m in pat.finditer(text):
                value = m.group(1) if m.groups() else m.group(0)
                low = value.lower()
                if label == "hard-coded credential" and any(w in low for w in PLACEHOLDER_WORDS):
                    continue
                masked = value[:4] + "..." if len(value) > 4 else "..."
                out.append(
                    Finding(
                        sev,
                        "secrets",
                        rel,
                        line_of(text, m.start()),
                        f"{label} found (value starts {masked}); move it to a secret manager",
                    )
                )
    return out


def check_model_pins(files) -> list[Finding]:
    out = []
    for rel, text in files:
        if not rel.endswith(
            (".py", ".js", ".ts", ".tsx", ".jsx", ".yaml", ".yml", ".json", ".toml", ".env", ".cfg", ".ini")
        ):
            continue
        for m in MODEL_RE.finditer(text):
            value = m.group(1).strip()
            if any(c in value for c in "{}$ "):
                continue
            low = value.lower()
            line = line_of(text, m.start())
            if "latest" in low:
                out.append(
                    Finding(
                        "error",
                        "model-pins",
                        rel,
                        line,
                        f"model id '{value}' is a moving alias; pin a dated or snapshot id",
                    )
                )
            elif low.startswith(MODEL_FAMILIES) and not PIN_RE.search(low):
                out.append(
                    Finding(
                        "warning",
                        "model-pins",
                        rel,
                        line,
                        f"model id '{value}' has no date or version; confirm it is a fixed snapshot",
                    )
                )
    return out


def check_call_bounds(files) -> list[Finding]:
    out = []
    for rel, text in files:
        if not rel.endswith(".py"):
            continue
        client_timeout = bool(CLIENT_TIMEOUT_RE.search(text))
        for m in LLM_CALL_RE.finditer(text):
            args = call_args(text, m.end())
            line = line_of(text, m.start())
            if "**" in args:
                out.append(
                    Finding("info", "llm-call-bounds", rel, line, "call takes **kwargs; limits could not be checked")
                )
                continue
            if not TOKEN_LIMIT_RE.search(args):
                out.append(
                    Finding(
                        "warning",
                        "llm-call-bounds",
                        rel,
                        line,
                        "model call has no output token limit (max_tokens or similar)",
                    )
                )
            if "timeout" not in args and not client_timeout:
                out.append(
                    Finding(
                        "warning",
                        "llm-call-bounds",
                        rel,
                        line,
                        "model call has no timeout (and none found on the client)",
                    )
                )
    return out


def uses_llm(files) -> bool:
    return any(rel.endswith(".py") and (LLM_IMPORT_RE.search(text) or LLM_CALL_RE.search(text)) for rel, text in files)


def check_eval_artifacts(files, all_rel: list[str]) -> list[Finding]:
    if not uses_llm(files):
        return []
    eval_files = [r for r in all_rel if is_eval_path(r)]
    if not eval_files:
        return [
            Finding(
                "error",
                "eval-artifacts",
                ".",
                0,
                "model calls found but no eval files (expected a path like evals/ or eval_*.py)",
            )
        ]
    out = []
    if not any(Path(r).name.lower() in {"gates.yaml", "gates.yml", "gates.json"} for r in all_rel):
        out.append(
            Finding(
                "warning", "eval-artifacts", ".", 0, "no gates file (for example evals/gates.yaml) that sets pass rules"
            )
        )
    return out


def check_baseline(root: Path, all_rel: list[str], files) -> list[Finding]:
    if not uses_llm(files):
        return []
    eval_files = [r for r in all_rel if is_eval_path(r)]
    if not eval_files:
        return []
    candidates = [
        r for r in all_rel if is_eval_path(r) and "baseline" in Path(r).name.lower() and r.endswith((".json", ".jsonl"))
    ]
    if not candidates:
        return [
            Finding(
                "warning",
                "baseline-valid",
                ".",
                0,
                "evals exist but no baseline result file was found (name containing 'baseline')",
            )
        ]
    out = []
    for rel in candidates:
        path = root / rel
        text = read_text(path)
        if text is None:
            continue
        if rel.endswith(".jsonl"):
            first = next((ln for ln in text.splitlines() if ln.strip()), "")
            try:
                row = json.loads(first)
            except json.JSONDecodeError:
                out.append(Finding("error", "baseline-valid", rel, 1, "first line is not valid JSON"))
                continue
            if not isinstance(row, dict) or "id" not in row:
                out.append(Finding("error", "baseline-valid", rel, 1, "rows need an 'id' field"))
            continue
        try:
            doc = json.loads(text)
        except json.JSONDecodeError as exc:
            out.append(Finding("error", "baseline-valid", rel, 1, f"invalid JSON: {exc.msg}"))
            continue
        if not isinstance(doc, dict):
            out.append(Finding("error", "baseline-valid", rel, 1, "expected a JSON object"))
            continue
        missing = [k for k in ("dataset", "metrics") if k not in doc]
        if "system" not in doc and "model" not in doc:
            missing.append("system")
        if missing:
            out.append(Finding("error", "baseline-valid", rel, 1, "baseline result lacks: " + ", ".join(missing)))
    return out


def check_prompt_inline(files) -> list[Finding]:
    out = []
    for rel, text in files:
        if not rel.endswith(".py"):
            continue
        for m in INLINE_PROMPT_RE.finditer(text):
            body = m.group(2)
            low = body.lower()
            if len(body) >= 300 and any(h in low for h in PROMPT_HINTS):
                out.append(
                    Finding(
                        "warning",
                        "prompt-inline",
                        rel,
                        line_of(text, m.start()),
                        "long prompt-like string in code; move it to a versioned prompt file",
                    )
                )
    return out


def load_files(root: Path, excludes: list[str]):
    files, all_rel = [], []
    for path, rel in iter_files(root, excludes):
        all_rel.append(rel)
        text = read_text(path)
        if text is not None:
            files.append((rel, text))
    return files, all_rel


def run_checks(root: Path, only: list[str], excludes: list[str]) -> list[Finding]:
    files, all_rel = load_files(root, excludes)
    results: list[Finding] = []
    if "secrets" in only:
        results += check_secrets(files)
    if "model-pins" in only:
        results += check_model_pins(files)
    if "llm-call-bounds" in only:
        results += check_call_bounds(files)
    if "eval-artifacts" in only:
        results += check_eval_artifacts(files, all_rel)
    if "baseline-valid" in only:
        results += check_baseline(root, all_rel, files)
    if "prompt-inline" in only:
        results += check_prompt_inline(files)
    results.sort(key=lambda f: (-SEVERITY_ORDER[f.severity], f.rule, f.path, f.line))
    return results


# --------------------------------------------------------------------------
# scan
# --------------------------------------------------------------------------


def scan(root: Path, excludes: list[str]) -> dict:
    files, all_rel = load_files(root, excludes)
    inv = {
        "root": str(root),
        "files_read": len(files),
        "llm_calls": [],
        "llm_libraries": [],
        "models": [],
        "prompt_files": [],
        "tool_definitions": [],
        "retrieval": [],
        "mcp": [],
        "eval_paths": [r for r in all_rel if is_eval_path(r)],
    }
    libs, models = set(), set()
    for rel, text in files:
        for m in LLM_IMPORT_RE.finditer(text):
            libs.add(m.group(0).split()[1].split(".")[0])
        if rel.endswith(".py"):
            for m in LLM_CALL_RE.finditer(text):
                inv["llm_calls"].append({"path": rel, "line": line_of(text, m.start())})
        for m in MODEL_RE.finditer(text):
            value = m.group(1).strip()
            if value.lower().startswith(MODEL_FAMILIES):
                models.add(value)
        if TOOL_HINTS.search(text):
            inv["tool_definitions"].append(rel)
        if RETRIEVAL_HINTS.search(text):
            inv["retrieval"].append(rel)
        if MCP_HINTS.search(text) or Path(rel).name == ".mcp.json":
            inv["mcp"].append(rel)
    for rel in all_rel:
        low = rel.lower()
        if "prompt" in low and rel.endswith((".md", ".txt", ".yaml", ".yml", ".j2")):
            inv["prompt_files"].append(rel)
    inv["llm_libraries"] = sorted(libs)
    inv["models"] = sorted(models)
    return inv


# --------------------------------------------------------------------------
# compare (paired bootstrap)
# --------------------------------------------------------------------------


def load_scores(path: str, id_field: str, metric: str) -> dict[str, float]:
    scores: dict[str, float] = {}
    with open(path, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise SystemExit(f"{path}:{n}: invalid JSON: {exc.msg}") from None
            if not isinstance(row, dict) or id_field not in row or metric not in row:
                raise SystemExit(f"{path}:{n}: each row needs '{id_field}' and '{metric}'")
            value = row[metric]
            if isinstance(value, bool):
                value = 1.0 if value else 0.0
            elif not isinstance(value, (int, float)):
                raise SystemExit(f"{path}:{n}: '{metric}' must be a number or boolean")
            key = str(row[id_field])
            if key in scores:
                raise SystemExit(f"{path}:{n}: duplicate id '{key}'")
            scores[key] = float(value)
    return scores


def paired_bootstrap(diffs: list[float], resamples: int, seed: int, alpha: float = 0.05):
    rng = random.Random(seed)
    n = len(diffs)
    means = sorted(sum(rng.choices(diffs, k=n)) / n for _ in range(resamples))
    lo = means[int((alpha / 2) * resamples)]
    hi = means[min(resamples - 1, int((1 - alpha / 2) * resamples))]
    return lo, hi


def compare(base_path, cand_path, metric, id_field, resamples, seed, margin) -> dict:
    base = load_scores(base_path, id_field, metric)
    cand = load_scores(cand_path, id_field, metric)
    shared = sorted(set(base) & set(cand))
    if not shared:
        raise SystemExit("no shared ids between the two files")
    diffs = [cand[i] - base[i] for i in shared]
    n = len(diffs)
    mean_diff = sum(diffs) / n
    lo, hi = paired_bootstrap(diffs, resamples, seed)
    if lo > 0:
        verdict = "improved"
    elif hi < 0:
        verdict = "regressed"
    else:
        verdict = "inconclusive"
    return {
        "metric": metric,
        "n": n,
        "only_in_baseline": len(set(base) - set(cand)),
        "only_in_candidate": len(set(cand) - set(base)),
        "baseline_mean": sum(base[i] for i in shared) / n,
        "candidate_mean": sum(cand[i] for i in shared) / n,
        "diff": mean_diff,
        "ci95": [lo, hi],
        "resamples": resamples,
        "seed": seed,
        "verdict": verdict,
        "non_inferior": lo > -abs(margin),
        "margin": abs(margin),
    }


# --------------------------------------------------------------------------
# sample-size
# --------------------------------------------------------------------------


def sample_size(baseline: float, delta: float, alpha: float, power: float) -> dict:
    if not 0 < baseline < 1:
        raise SystemExit("--baseline must be between 0 and 1")
    p1, p2 = baseline, baseline + delta
    if not 0 < p2 < 1:
        raise SystemExit("--baseline plus --delta must stay between 0 and 1")
    if delta == 0:
        raise SystemExit("--delta must not be 0")
    nd = NormalDist()
    z_a = nd.inv_cdf(1 - alpha / 2)
    z_b = nd.inv_cdf(power)
    pbar = (p1 + p2) / 2
    num = z_a * math.sqrt(2 * pbar * (1 - pbar)) + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    n_per_arm = math.ceil(num**2 / (delta**2))
    n_interval = math.ceil((z_a**2) * p1 * (1 - p1) / (delta**2))
    return {
        "baseline": p1,
        "target": round(p2, 6),
        "alpha": alpha,
        "power": power,
        "cases_per_system_independent": n_per_arm,
        "cases_for_interval_half_width_equal_to_delta": n_interval,
        "note": (
            "Independent two-proportion estimate. Comparing both systems on the same cases "
            "(paired) usually needs fewer. Slices need their own sample."
        ),
    }


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------


def print_findings(findings: list[Finding], as_json: bool) -> None:
    if as_json:
        print(json.dumps([asdict(f) for f in findings], indent=2))
        return
    if not findings:
        print("no findings")
        return
    for f in findings:
        where = f"{f.path}:{f.line}" if f.line else f.path
        print(f"{f.severity:<7} {f.rule:<16} {where}  {f.message}")
    counts = {s: sum(1 for f in findings if f.severity == s) for s in ("error", "warning", "info")}
    print(f"\n{counts['error']} error, {counts['warning']} warning, {counts['info']} info")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="aisecheck", description=__doc__.split("\n\n")[0])
    p.add_argument("--version", action="version", version=f"aisecheck {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    sc = sub.add_parser("scan", help="inventory of AI-related code and config")
    sc.add_argument("--path", default=".")
    sc.add_argument("--exclude", action="append", default=[])
    sc.add_argument("--json", action="store_true")

    ck = sub.add_parser("check", help="static checks")
    ck.add_argument("--path", default=".")
    ck.add_argument("--only", action="append", choices=ALL_CHECKS)
    ck.add_argument("--exclude", action="append", default=[])
    ck.add_argument("--fail-on", choices=["error", "warning", "never"], default="error")
    ck.add_argument("--json", action="store_true")

    cp = sub.add_parser("compare", help="paired bootstrap comparison")
    cp.add_argument("baseline")
    cp.add_argument("candidate")
    cp.add_argument("--metric", required=True)
    cp.add_argument("--id-field", default="id")
    cp.add_argument("--resamples", type=int, default=10000)
    cp.add_argument("--seed", type=int, default=0)
    cp.add_argument("--margin", type=float, default=0.0, help="allowed loss for the non-inferiority flag")
    cp.add_argument("--json", action="store_true")

    ss = sub.add_parser("sample-size", help="cases needed to detect a difference in pass rate")
    ss.add_argument("--baseline", type=float, required=True)
    ss.add_argument("--delta", type=float, required=True)
    ss.add_argument("--alpha", type=float, default=0.05)
    ss.add_argument("--power", type=float, default=0.80)
    ss.add_argument("--json", action="store_true")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.cmd == "scan":
        root = Path(args.path).resolve()
        inv = scan(root, args.exclude)
        if args.json:
            print(json.dumps(inv, indent=2))
        else:
            for key, value in inv.items():
                if isinstance(value, list):
                    print(f"{key}: {len(value)}")
                    for item in value[:20]:
                        print(f"  {item}")
                else:
                    print(f"{key}: {value}")
        return 0

    if args.cmd == "check":
        root = Path(args.path).resolve()
        findings = run_checks(root, args.only or ALL_CHECKS, args.exclude)
        print_findings(findings, args.json)
        worst = max((SEVERITY_ORDER[f.severity] for f in findings), default=-1)
        if args.fail_on == "never":
            return 0
        limit = SEVERITY_ORDER[args.fail_on]
        return 1 if worst >= limit else 0

    if args.cmd == "compare":
        res = compare(args.baseline, args.candidate, args.metric, args.id_field, args.resamples, args.seed, args.margin)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            lo, hi = res["ci95"]
            print(
                f"metric {res['metric']}: n={res['n']} "
                f"baseline={res['baseline_mean']:.4f} candidate={res['candidate_mean']:.4f}"
            )
            print(
                f"diff {res['diff']:+.4f}  95% CI [{lo:+.4f}, {hi:+.4f}]  "
                f"({res['resamples']} resamples, seed {res['seed']})"
            )
            print(f"verdict: {res['verdict']}  non_inferior(margin {res['margin']}): {res['non_inferior']}")
            if res["only_in_baseline"] or res["only_in_candidate"]:
                print(
                    f"unpaired ids ignored: {res['only_in_baseline']} baseline-only, "
                    f"{res['only_in_candidate']} candidate-only"
                )
        return 1 if res["verdict"] == "regressed" else 0

    if args.cmd == "sample-size":
        res = sample_size(args.baseline, args.delta, args.alpha, args.power)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(
                f"baseline {res['baseline']:.3f} -> target {res['target']:.3f} "
                f"(alpha {res['alpha']}, power {res['power']})"
            )
            print(f"cases per system, independent samples: {res['cases_per_system_independent']}")
            print(
                f"cases for a 95% interval half-width of {abs(args.delta)}: "
                f"{res['cases_for_interval_half_width_equal_to_delta']}"
            )
            print(res["note"])
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
