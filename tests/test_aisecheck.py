"""Tests for plugin/runtime/aisecheck.py. Run with: python3 -m pytest tests -q"""

import importlib.util
import json
import math
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "plugin" / "runtime" / "aisecheck.py"

spec = importlib.util.spec_from_file_location("aisecheck", SCRIPT)
aisecheck = importlib.util.module_from_spec(spec)
sys.modules["aisecheck"] = aisecheck
spec.loader.exec_module(aisecheck)


# Fake secrets are built at run time so no credential-like literal sits in this repo.
FAKE_PROVIDER_KEY = "sk-" + "A1b2C3d4E5f6G7h8I9j0K1l2"
FAKE_CLOUD_KEY = "AKIA" + "ABCDEFGHIJKLMNOP"


def write(tmp_path, rel, text):
    path = tmp_path / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def rules(findings):
    return {(f.rule, f.severity) for f in findings}


# ---------------------------------------------------------------- sample-size


def test_sample_size_matches_hand_calculation():
    res = aisecheck.sample_size(0.80, 0.05, 0.05, 0.80)
    # Hand calculation in the design notes gives about 905 to 906 per system.
    assert 900 <= res["cases_per_system_independent"] <= 912
    # Interval half-width: n = 1.96^2 * 0.8 * 0.2 / 0.05^2 = 246.0
    assert 245 <= res["cases_for_interval_half_width_equal_to_delta"] <= 247


def test_sample_size_rejects_bad_input():
    for args in [(1.2, 0.05), (0.8, 0.0), (0.98, 0.05)]:
        try:
            aisecheck.sample_size(args[0], args[1], 0.05, 0.8)
        except SystemExit:
            continue
        raise AssertionError(f"expected SystemExit for {args}")


# ---------------------------------------------------------------- compare


def write_scores(path, values):
    with open(path, "w", encoding="utf-8") as fh:
        for i, v in enumerate(values):
            fh.write(json.dumps({"id": f"c{i}", "score": v}) + "\n")


def test_compare_detects_improvement(tmp_path):
    base = [1, 0, 1, 0, 0, 1, 0, 0, 1, 0] * 20
    cand = [1, 1, 1, 0, 1, 1, 0, 1, 1, 0] * 20
    write_scores(tmp_path / "b.jsonl", base)
    write_scores(tmp_path / "c.jsonl", cand)
    res = aisecheck.compare(str(tmp_path / "b.jsonl"), str(tmp_path / "c.jsonl"), "score", "id", 2000, 0, 0.0)
    assert res["verdict"] == "improved"
    assert res["diff"] > 0.2
    assert res["ci95"][0] > 0


def test_compare_detects_regression_and_exit_code(tmp_path):
    write_scores(tmp_path / "b.jsonl", [1, 1, 1, 0] * 50)
    write_scores(tmp_path / "c.jsonl", [0, 1, 0, 0] * 50)
    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "compare",
            str(tmp_path / "b.jsonl"),
            str(tmp_path / "c.jsonl"),
            "--metric",
            "score",
            "--resamples",
            "1000",
        ],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 1
    assert "regressed" in proc.stdout


def test_compare_inconclusive_for_identical_runs(tmp_path):
    vals = [1, 0, 1, 1, 0, 1, 0, 1] * 5
    write_scores(tmp_path / "b.jsonl", vals)
    write_scores(tmp_path / "c.jsonl", vals)
    res = aisecheck.compare(str(tmp_path / "b.jsonl"), str(tmp_path / "c.jsonl"), "score", "id", 500, 0, 0.0)
    assert res["verdict"] == "inconclusive"
    assert res["diff"] == 0


def test_compare_is_deterministic_for_a_seed(tmp_path):
    write_scores(tmp_path / "b.jsonl", [1, 0, 0, 1, 0, 1, 1, 0] * 10)
    write_scores(tmp_path / "c.jsonl", [1, 1, 0, 1, 1, 1, 1, 0] * 10)
    args = (str(tmp_path / "b.jsonl"), str(tmp_path / "c.jsonl"), "score", "id", 500, 7, 0.0)
    assert aisecheck.compare(*args)["ci95"] == aisecheck.compare(*args)["ci95"]


def test_compare_pairs_by_id_and_reports_unpaired(tmp_path):
    (tmp_path / "b.jsonl").write_text('{"id":"a","score":1}\n{"id":"b","score":0}\n{"id":"only-b","score":1}\n')
    (tmp_path / "c.jsonl").write_text('{"id":"b","score":1}\n{"id":"a","score":1}\n{"id":"only-c","score":0}\n')
    res = aisecheck.compare(str(tmp_path / "b.jsonl"), str(tmp_path / "c.jsonl"), "score", "id", 200, 0, 0.0)
    assert res["n"] == 2
    assert res["only_in_baseline"] == 1 and res["only_in_candidate"] == 1


def test_compare_rejects_duplicate_ids(tmp_path):
    (tmp_path / "b.jsonl").write_text('{"id":"a","score":1}\n{"id":"a","score":0}\n')
    (tmp_path / "c.jsonl").write_text('{"id":"a","score":1}\n')
    try:
        aisecheck.compare(str(tmp_path / "b.jsonl"), str(tmp_path / "c.jsonl"), "score", "id", 100, 0, 0.0)
    except SystemExit as exc:
        assert "duplicate" in str(exc)
    else:
        raise AssertionError("expected SystemExit")


def test_bootstrap_interval_contains_true_mean_for_simple_case():
    diffs = [1.0] * 50 + [0.0] * 50  # mean 0.5
    lo, hi = aisecheck.paired_bootstrap(diffs, 2000, 1)
    assert lo < 0.5 < hi
    assert math.isclose((lo + hi) / 2, 0.5, abs_tol=0.03)


# ---------------------------------------------------------------- check


def test_secrets_found_and_masked(tmp_path):
    write(tmp_path, "app/config.py", f'KEY = "{FAKE_PROVIDER_KEY}"\nAWS = "{FAKE_CLOUD_KEY}"\n')
    findings = aisecheck.run_checks(tmp_path, ["secrets"], [])
    assert ("secrets", "error") in rules(findings)
    assert len(findings) == 2
    assert all(FAKE_PROVIDER_KEY not in f.message for f in findings)


def test_placeholder_credentials_are_ignored(tmp_path):
    write(tmp_path, "app/settings.py", 'api_key = "your-api-key-goes-here-1234"\n')
    assert aisecheck.run_checks(tmp_path, ["secrets"], []) == []


def test_generic_credential_is_a_warning(tmp_path):
    write(tmp_path, "app/db.py", 'password = "Zq81mXv0Tn5rLw29Hs"\n')
    findings = aisecheck.run_checks(tmp_path, ["secrets"], [])
    assert rules(findings) == {("secrets", "warning")}


def test_model_alias_is_error_and_undated_is_warning(tmp_path):
    write(
        tmp_path,
        "app/llm.py",
        'a = dict(model="gpt-latest")\nb = dict(model="claude-sonnet-x")\n'
        'c = dict(model="gpt-4o-2024-08-06")\nd = dict(model="my-local-thing")\n',
    )
    findings = aisecheck.run_checks(tmp_path, ["model-pins"], [])
    by_line = {f.line: f.severity for f in findings}
    assert by_line == {1: "error", 2: "warning"}


def test_call_bounds_flags_missing_limits(tmp_path):
    write(
        tmp_path,
        "app/llm.py",
        (
            "from openai import OpenAI\n"
            "client = OpenAI()\n"
            "def bad(p):\n"
            "    return client.chat.completions.create(model='m-2026-01-01', messages=p)\n"
            "def good(p):\n"
            "    return client.chat.completions.create(model='m-2026-01-01', messages=p,\n"
            "                                          max_tokens=300, timeout=20)\n"
        ),
    )
    findings = aisecheck.run_checks(tmp_path, ["llm-call-bounds"], [])
    assert {f.line for f in findings} == {4}
    assert len(findings) == 2


def test_client_level_timeout_is_accepted(tmp_path):
    write(
        tmp_path,
        "app/llm.py",
        (
            "from anthropic import Anthropic\n"
            "client = Anthropic(timeout=30)\n"
            "r = client.messages.create(model='m-2026-01-01', max_tokens=100, messages=[])\n"
        ),
    )
    assert aisecheck.run_checks(tmp_path, ["llm-call-bounds"], []) == []


def test_eval_artifacts_required_when_llm_used(tmp_path):
    write(tmp_path, "app/llm.py", "import openai\n")
    findings = aisecheck.run_checks(tmp_path, ["eval-artifacts"], [])
    assert ("eval-artifacts", "error") in rules(findings)


def test_eval_artifacts_ok_with_gates(tmp_path):
    write(tmp_path, "app/llm.py", "import openai\n")
    write(tmp_path, "evals/cases.jsonl", '{"id":"1"}\n')
    write(tmp_path, "evals/gates.yaml", "primary: {}\n")
    assert aisecheck.run_checks(tmp_path, ["eval-artifacts"], []) == []


def test_no_llm_no_eval_findings(tmp_path):
    write(tmp_path, "app/util.py", "def f():\n    return 1\n")
    assert aisecheck.run_checks(tmp_path, ["eval-artifacts", "baseline-valid"], []) == []


def test_baseline_missing_and_invalid(tmp_path):
    write(tmp_path, "app/llm.py", "import openai\n")
    write(tmp_path, "evals/cases.jsonl", '{"id":"1"}\n')
    missing = aisecheck.run_checks(tmp_path, ["baseline-valid"], [])
    assert ("baseline-valid", "warning") in rules(missing)
    write(tmp_path, "evals/results/baseline.json", json.dumps({"metrics": {}}))
    bad = aisecheck.run_checks(tmp_path, ["baseline-valid"], [])
    assert ("baseline-valid", "error") in rules(bad)
    write(
        tmp_path,
        "evals/results/baseline.json",
        json.dumps({"dataset": "d@v1", "system": {"model": "m"}, "metrics": {"acc": 0.8}}),
    )
    assert aisecheck.run_checks(tmp_path, ["baseline-valid"], []) == []


def test_inline_prompt_detected(tmp_path):
    body = "You are a helpful assistant. " * 20
    write(tmp_path, "app/prompts.py", f'SYSTEM = """{body}"""\nSHORT = """You are brief."""\n')
    findings = aisecheck.run_checks(tmp_path, ["prompt-inline"], [])
    assert len(findings) == 1 and findings[0].rule == "prompt-inline"


def test_vendor_dirs_and_excludes_are_skipped(tmp_path):
    write(tmp_path, "node_modules/x/a.py", f'K = "{FAKE_PROVIDER_KEY}"\n')
    write(tmp_path, "fixtures/b.py", f'K = "{FAKE_PROVIDER_KEY}"\n')
    findings = aisecheck.run_checks(tmp_path, ["secrets"], ["fixtures/*"])
    assert findings == []


def test_check_exit_codes(tmp_path):
    write(tmp_path, "app/c.py", f'K = "{FAKE_PROVIDER_KEY}"\n')
    cmd = [sys.executable, str(SCRIPT), "check", "--path", str(tmp_path), "--only", "secrets"]
    assert subprocess.run(cmd, capture_output=True, text=True).returncode == 1
    assert subprocess.run([*cmd, "--fail-on", "never"], capture_output=True, text=True).returncode == 0


# ---------------------------------------------------------------- scan


def test_scan_inventory(tmp_path):
    write(
        tmp_path,
        "app/llm.py",
        (
            "from openai import OpenAI\n"
            "client = OpenAI()\n"
            "r = client.chat.completions.create(model='gpt-4o-2024-08-06', messages=[])\n"
        ),
    )
    write(tmp_path, "app/tools.py", "@mcp.tool()\ndef f():\n    pass\n")
    write(tmp_path, "prompts/answer.md", "You are...")
    write(tmp_path, "evals/cases.jsonl", '{"id":"1"}\n')
    inv = aisecheck.scan(tmp_path, [])
    assert inv["llm_libraries"] == ["openai"]
    assert inv["models"] == ["gpt-4o-2024-08-06"]
    assert len(inv["llm_calls"]) == 1
    assert "app/tools.py" in inv["tool_definitions"]
    assert "prompts/answer.md" in inv["prompt_files"]
    assert "evals/cases.jsonl" in inv["eval_paths"]
