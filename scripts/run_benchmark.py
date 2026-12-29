"""Compare prompts on fixed cases. Demo runs measure plumbing only."""
import csv, json, os, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from dotenv import load_dotenv
load_dotenv(ROOT/".env")
from backend.app.schemas import Brief
from backend.app.engine import generate

def main():
    cases=json.loads((ROOT/"data/evaluation_cases/cases.json").read_text())
    rows=[]; seen={"v1":set(),"v2":set()}
    for case in cases:
        for version in ("v1","v2"):
            t=time.perf_counter()
            row={"case":case["id"],"version":version,"topic":case["brief"]["topic"]}
            try:
                b=Brief(**case["brief"],prompt_version=version)
                c,v,e,p=generate(b)
                fingerprint=json.dumps(c["questions"] or c["words"],sort_keys=True).lower()
                duplicate=fingerprint in seen[version]; seen[version].add(fingerprint)
                usage=p.get("usage") or {}
                cost=None
                if usage and os.getenv("INPUT_COST_PER_M") and os.getenv("OUTPUT_COST_PER_M"):
                    cost=(usage.get("input_tokens",0)*float(os.environ["INPUT_COST_PER_M"])+usage.get("output_tokens",0)*float(os.environ["OUTPUT_COST_PER_M"]))/1_000_000
                row.update(provider=p["provider"],model=p["model"],schema_pass=True,validation_pass=v["passed"],
                           score=e.get("score"),dimensions=e.get("scores"),categories=[i["category"] for i in v["issues"]]+e.get("categories",[]),
                           duplicate=duplicate,usage=usage,estimated_cost_usd=cost,prompt_text=p["prompt_text"],input=p["input"],settings=p.get("settings",{}))
            except Exception as exc:
                row.update(schema_pass=False,validation_pass=False,error=type(exc).__name__)
            row["latency_ms"]=round((time.perf_counter()-t)*1000,2); rows.append(row)
    out=ROOT/"reports/benchmarks"; out.mkdir(parents=True,exist_ok=True)
    (out/"comparison.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
    keys=["case","version","topic","provider","model","schema_pass","validation_pass","score","duplicate","latency_ms","estimated_cost_usd"]
    with (out/"comparison.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=keys,extrasaction="ignore");w.writeheader();w.writerows(rows)
    lines=["# Prompt comparison","", "Each case runs once per version. Scores are subjective judge estimates. Demo output is curated and cannot establish prompt improvement.","",
           "| Version | Runs | Schema pass | Validation pass | Judge mean | Duplicate rate | Mean latency ms |","|---|---:|---:|---:|---:|---:|---:|"]
    for v in ("v1","v2"):
        rs=[r for r in rows if r["version"]==v]; scores=[r["score"] for r in rs if r.get("score") is not None]
        lines.append(f"| {v} | {len(rs)} | {sum(r['schema_pass'] for r in rs)}/{len(rs)} | {sum(r['validation_pass'] for r in rs)}/{len(rs)} | {round(sum(scores)/len(scores),2) if scores else 'N/A'} | {sum(bool(r.get('duplicate')) for r in rs)}/{len(rs)} | {round(sum(r['latency_ms'] for r in rs)/len(rs),2)} |")
    from collections import Counter
    lines+=["","## Providers",str(dict(Counter(r.get("provider","failed") for r in rows))),"","## Failure categories",str(dict(Counter(c for r in rows for c in r.get("categories",[])))),"","## Limitations","No significance test is performed. A single run per case cannot establish improvement. Demo runs do not evaluate an LLM. Costs are reported only when token usage and configured prices are available."]
    (out/"comparison.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    from export_benchmark_report import export
    export()
    print("\n".join(lines))
if __name__=="__main__": main()
