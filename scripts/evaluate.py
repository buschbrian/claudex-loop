"""Summarize private Claudex review results locally, without launching a model."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
from statistics import median

DECISIONS = ("accepted", "rejected", "deferred")


def load_runs(root: Path, labels: dict) -> dict:
    if not root.is_dir() or not isinstance(labels, dict):
        raise ValueError("Expected a run directory and a JSON object of decisions.")
    runs = {}
    for path in sorted(root.rglob("claudex-*/result.json")):
        name = path.parent.name
        record = json.loads(path.read_text(encoding="utf-8"))
        if record["mode"] not in ("review", "inspect"):
            continue
        if name in runs:
            raise ValueError(f"Duplicate run folder name: {name}")
        sidecar = path.with_name("evaluation.json")
        if sidecar.exists() and name in labels:
            raise ValueError(f"Two sets of decisions for {name}")
        label = json.loads(sidecar.read_text(encoding="utf-8")) if sidecar.exists() else labels.get(name, {})
        if not isinstance(label, dict) or label.keys() - {*DECISIONS, "repair_of", "source", "failure"}:
            raise ValueError(f"Invalid evaluation fields for {name}")
        if record["status"] not in ("completed", "failed", "running"):
            raise ValueError(f"Unknown status for {name}")
        complete = record["status"] == "completed"
        findings = record["response"]["findings"] if complete else []
        ids = {f["id"] for f in findings}
        seen = set()
        for decision in DECISIONS:
            values = label.get(decision, [])
            if (not isinstance(values, list) or len(values) != len(set(values))
                    or not set(values) <= ids or seen.intersection(values)):
                raise ValueError(f"Unknown or duplicate finding in {name}")
            seen.update(values)
        if "failure" in label and (record["status"] != "failed" or label["failure"] != "usage_limit"):
            raise ValueError(f"Invalid failure classification for {name}")
        if complete:
            seconds = record["elapsed_seconds"]
            if not math.isfinite(seconds) or seconds < 0 or len(ids) != len(findings):
                raise ValueError(f"Invalid timing or duplicate finding in {name}")
        runs[name] = (record, label)
    if not runs or labels.keys() - runs.keys():
        raise ValueError("No review records found or decisions refer to missing runs.")
    return runs


def revision(record: dict):
    if record["mode"] == "inspect":
        return record["snapshot"]["sha256"]
    return record["plan_sha256"]


def summarize(runs: dict) -> dict:
    groups = defaultdict(list)
    repairs = {}
    comparisons = defaultdict(set)
    for name, (r, label) in runs.items():
        model = r["requested_model"] or "unknown"
        route = (r["roles"]["host"], r["provider"], model, r["requested_effort"] or "unknown", r["mode"])
        groups[route].append((r, label))
        if "repair_of" in label:
            parent = label["repair_of"]
            prior, _ = runs[parent]
            if (parent in repairs or prior["status"] != "completed" or r["status"] != "completed"
                    or prior["response"]["verdict"] != "REVISE" or prior["mode"] != r["mode"]
                    or prior["repo"] != r["repo"] or prior["started_at"] >= r["started_at"]
                    or revision(prior) == revision(r)):
                raise ValueError(f"Invalid repair link for {name}")
            repairs[parent] = name
        if r["status"] == "completed" and not r.get("previous") and r["requested_model"]:
            context = revision(r) if r["mode"] == "inspect" else r.get("head")
            if context:
                comparisons[r["repo"], r["mode"], r["plan_sha256"], context].add((r["provider"], model))

    chains = []
    for name in repairs.keys() - set(repairs.values()):
        length = 0
        while name in repairs:
            name = repairs[name]
            length += 1
        chains.append(length)

    rows = []
    for (host, provider, model, effort, mode), turns in sorted(groups.items()):
        statuses = Counter(r["status"] for r, _ in turns)
        completed = [r for r, _ in turns if r["status"] == "completed"]
        times = [r["elapsed_seconds"] for r in completed]
        counts = {k: sum(len(label.get(k, [])) for _, label in turns) for k in DECISIONS}
        total = sum(len(r["response"]["findings"]) for r in completed)
        rows.append({
            "host": host, "provider": provider, "requested_model": model, "effort": effort, "mode": mode,
            "completed": len(completed), "failed": statuses["failed"], "unfinished": statuses["running"],
            "usage_limits": sum(label.get("failure") == "usage_limit" for _, label in turns),
            "observed_match": sum(r.get("observed_models") == [model] for r in completed),
            "median_completed_seconds": round(median(times), 2) if times else None,
            "verdicts": dict(Counter(r["response"]["verdict"] for r in completed)),
            **counts, "unlabeled": total - sum(counts.values()),
            "revised_returns": sum("repair_of" in label for _, label in turns),
        })
    metrics = ("completed", "failed", "unfinished", "usage_limits", "observed_match",
               *DECISIONS, "unlabeled", "revised_returns")
    return {
        "turns": len(runs), "routes": rows,
        "totals": {key: sum(row[key] for row in rows) for key in metrics},
        "repair_chain_lengths": sorted(chains),
        "matched_input_candidates": sum(len(models) > 1 for models in comparisons.values()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Private directory containing claudex-*/result.json runs.")
    parser.add_argument("--labels", type=Path, help="Optional historical decisions keyed by run folder name.")
    args = parser.parse_args()
    try:
        labels = json.loads(args.labels.read_text(encoding="utf-8")) if args.labels else {}
        report = summarize(load_runs(args.root, labels))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.error(f"Cannot evaluate run archive: {exc}")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
