#!/usr/bin/env python3
"""The results of the AD benchmarks, `benchmarks/ad/results.json`, from the logs of a GradBench run. The page
(`benchmarks/ad/index.html`, `app.js`) draws them.

    scripts/ad_results.py RUN_DIR --numleanad REV --date YYYY-MM-DD --machine "CPU"

RUN_DIR holds `<tool>/<eval>.jsonl`, as `tools/scilean/run-local.sh` of the gradbench fork writes them. Each evaluate
message of a log becomes one point: its function, its input (the eval's description of it), the number of runs the
tool made, their mean (GradBench's own score, `crates/gradbench/src/stats.rs`, first run included) and their minimum,
and whether the eval found the output right.
"""
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "benchmarks/ad/results.json"

TOOLS = {
    "scilean": {"name": "SciLean (NumLeanAD)",
                "source": "https://github.com/scilean/NumLeanAD/blob/{rev}/Benchmarks/NumLeanADGradBench/{file}"},
    "manual": {"name": "Hand-written C++",
               "source": "https://github.com/gradbench/gradbench/blob/main/tools/manual/{file}"},
}
EVAL_SOURCE = "https://github.com/gradbench/gradbench/tree/main/evals/{eval}"
# the eval: its title, its primal and derivative functions, and the source file of each tool
EVALS = {
    "ba": ("Bundle adjustment", "objective", "jacobian", {"scilean": "Ba.lean", "manual": "ba.cpp"}),
    "det": ("Determinant", "primal", "gradient", {"scilean": "Det.lean", "manual": "det.cpp"}),
    "gmm": ("Gaussian mixture model", "objective", "jacobian", {"scilean": "Gmm.lean", "manual": "gmm.cpp"}),
    "ht": ("Hand tracking", "objective", "jacobian", {"scilean": "Ht.lean", "manual": "ht.cpp"}),
    "kmeans": ("k-means", "cost", "dir", {"scilean": "KMeans.lean", "manual": "kmeans.cpp"}),
    "llsq": ("Linear least squares", "primal", "gradient", {"scilean": "Llsq.lean", "manual": "llsq.cpp"}),
    "lse": ("Log-sum-exp", "primal", "gradient", {"scilean": "Lse.lean", "manual": "lse.cpp"}),
    "lstm": ("LSTM", "objective", "jacobian", {"scilean": "Lstm.lean", "manual": "lstm.cpp"}),
    "ode": ("ODE", "primal", "gradient", {"scilean": "Ode.lean", "manual": "ode.cpp"}),
    "particle": ("Particle", None, None, {"scilean": "Particle.lean"}),
    "saddle": ("Saddle point", None, None, {"scilean": "Saddle.lean"}),
}


def read_log(path):
    """The evaluate messages of one log, in order."""
    points, pending, by_id = [], None, {}
    for line in path.read_text().splitlines():
        entry = json.loads(line)
        if "message" in entry:
            msg = entry["message"]
            if msg.get("kind") == "analysis" and msg["of"] in by_id:
                by_id[msg["of"]]["valid"] = msg.get("valid", False)
            pending = msg if msg.get("kind") == "evaluate" else None
            continue
        resp = entry.get("response", {})
        if pending is not None and resp.get("id") == pending["id"]:
            times = [t["nanoseconds"] for t in resp.get("timings", []) if t["name"] == "evaluate"]
            ok = bool(times) and resp.get("success", False)
            point = {"function": pending["function"], "input": pending.get("description") or "",
                     "runs": len(times), "mean": statistics.fmean(times) / 1e9 if ok else None,
                     "min": min(times) / 1e9 if ok else None, "valid": None}
            points.append(point)
            by_id[pending["id"]] = point
            pending = None
    return points


def main(run_dir, rev, date, machine):
    evals = {}
    for name, (title, primal, derivative, files) in EVALS.items():
        tools = {}
        for tool, info in TOOLS.items():
            log = run_dir / tool / f"{name}.jsonl"
            if tool in files and log.exists():
                tools[tool] = {"source": info["source"].format(rev=rev, file=files[tool]), "points": read_log(log)}
        if tools:
            evals[name] = {"title": title, "primal": primal, "derivative": derivative,
                           "eval": EVAL_SOURCE.format(eval=name), "tools": tools}
    data = {"date": date, "machine": machine, "numleanad": rev,
            "tools": {t: i["name"] for t, i in TOOLS.items()}, "evals": evals}
    RESULTS.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print(f"{RESULTS}: {sum(len(t['points']) for e in evals.values() for t in e['tools'].values())} points")


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) != 7:
        sys.exit(__doc__)
    opts = dict(zip(args[1::2], args[2::2]))
    main(Path(args[0]), opts["--numleanad"], opts["--date"], opts["--machine"])
