"""Export per-version reports from the benchmark JSON."""
import json
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def export():
    folder=ROOT/"reports/benchmarks"
    rows=json.loads((folder/"comparison.json").read_text(encoding="utf-8"))
    for version,name in [("v1","baseline"),("v2","structured")]:
        runs=[r for r in rows if r["version"]==version]
        scores=[r["score"] for r in runs if r.get("score") is not None]
        dimensions={}
        for r in runs:
            for key,value in (r.get("dimensions") or {}).items():
                dimensions.setdefault(key,[]).append(value)
        costs=[r["estimated_cost_usd"] for r in runs if r.get("estimated_cost_usd") is not None]
        text=[f"# {name.title()} prompt report","",
              f"Version: {version}. Runs: {len(runs)}.",
              f"Providers: {dict(Counter(r.get('provider','failed') for r in runs))}.",
              f"Models: {dict(Counter(r.get('model','unavailable') for r in runs))}.",
              f"Schema passes: {sum(r['schema_pass'] for r in runs)}.",
              f"Validation passes: {sum(r['validation_pass'] for r in runs)}.",
              f"Duplicate outputs: {sum(bool(r.get('duplicate')) for r in runs)}.",
              f"Mean judge estimate: {round(sum(scores)/len(scores),2) if scores else 'not measured'}.",
              f"Mean total latency: {round(sum(r['latency_ms'] for r in runs)/len(runs),2) if runs else 'N/A'} ms.",
              f"Generation cost estimate: {round(sum(costs),6) if costs else 'not available'} USD.",
              "","## Dimensions"]
        text += [f"- {k}: {sum(v)/len(v):.2f}" for k,v in dimensions.items()] or ["No live judge dimensions measured."]
        text += ["","## Failures",str(dict(Counter(c for r in runs for c in r.get("categories",[])))),
                 "","## Interpretation","Demo outputs are curated. Live judge scores are subjective estimates. One observation per case cannot establish a statistically significant improvement."]
        (folder/(name+".md")).write_text("\n".join(text)+"\n",encoding="utf-8")
if __name__=="__main__": export()
