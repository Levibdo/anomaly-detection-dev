"""Generate local, offline visual and structured reports of synthetic results."""
import argparse
import json
from html import escape
from pathlib import Path

from .evaluation import evaluate

NAMES = {"statistical_baseline": "Statistical baseline", "isolation_forest": "Isolation Forest"}


def _percent(value):
    return "N/A" if value is None else f"{value:.1%}"


def timeline(result, name):
    rows = result["observations"]
    threshold = result["models"][name]["threshold"]
    scores = [r[name]["score"] for r in rows]
    low, high = min(min(scores), threshold), max(max(scores), threshold)
    span = high - low or 1
    width, height = 960, 220
    left, right, top, bottom = 62, 930, 28, 163

    def x(i):
        return left + (right - left) * i / max(len(rows) - 1, 1)

    def y(score):
        return bottom - (bottom - top) * (score - low) / span

    path = " ".join(f"{'M' if i == 0 else 'L'}{x(i):.2f},{y(score):.2f}" for i, score in enumerate(scores))
    elements = [
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="{escape(NAMES[name])} score timeline with threshold and alert classifications" xmlns="http://www.w3.org/2000/svg">',
        f'<path d="M{left},{top} V{bottom} H{right}" fill="none" stroke="#b6c3cc"/>',
        f'<path d="{path}" fill="none" stroke="#7891a2" stroke-width="1.15"/>',
        f'<line x1="{left}" y1="{y(threshold):.2f}" x2="{right}" y2="{y(threshold):.2f}" stroke="#a15e13" stroke-width="1.5" stroke-dasharray="5 4"/>',
        f'<text x="8" y="{top+4}" font-size="11">{high:.2f}</text>',
        f'<text x="8" y="{bottom}" font-size="11">{low:.2f}</text>',
    ]
    for i, row in enumerate(rows):
        point = row[name]
        anomalous, alert = row["injection_type"] is not None, point["alert"]
        px, py = x(i), y(point["score"])
        if alert and anomalous:
            elements.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="3.0" fill="#147c6b"/>')
        elif alert:
            elements.append(f'<path d="M{px-3:.2f},{py-3:.2f} l6,6 m-6,0 l6,-6" stroke="#b74824" stroke-width="1.6"/>')
        elif anomalous:
            elements.append(f'<path d="M{px:.2f},{bottom+5} v8" stroke="#734c9d" stroke-width="2"/>')
    elements.extend([
        f'<text x="{left}" y="203" font-size="11">{escape(rows[0]["timestamp"][:16].replace("T"," "))} UTC</text>',
        f'<text x="{right}" y="203" text-anchor="end" font-size="11">{escape(rows[-1]["timestamp"][:16].replace("T"," "))} UTC</text>',
        '</svg>',
    ])
    return "".join(elements)


def render_html(result):
    model_names = tuple(NAMES)
    metrics = result["models"]
    summary = []
    for key, label in (("precision","Precision"),("recall","Recall"),("f1","F1"),
                       ("false_positive_rate","False-positive rate"),("average_precision","Average precision")):
        summary.append(f"<tr><th>{label}</th>" + "".join(f"<td>{_percent(metrics[n][key])}</td>" for n in model_names) + "</tr>")
    for key, label in (("alerts","Total alerts"),("tp","True positives"),("fp","False positives"),("fn","Missed injections"),("tn","True negatives"),("calibration_alerts","Normal calibration alerts (400)")):
        summary.append(f"<tr><th>{label}</th>" + "".join(f"<td>{metrics[n][key]}</td>" for n in model_names) + "</tr>")
    per_type = []
    for kind in metrics[model_names[0]]["recall_by_type"]:
        entries = [metrics[n]["recall_by_type"][kind] for n in model_names]
        per_type.append(f"<tr><th>{escape(kind.replace('_',' ').title())}</th>" + "".join(f'<td>{e["detected"]}/{e["total"]} ({_percent(e["recall"])})</td>' for e in entries) + "</tr>")
    charts = "".join(f'<section><h2>{NAMES[n]}</h2><p>Score threshold: {metrics[n]["threshold"]:.6f}. Higher scores are more unusual.</p>{timeline(result,n)}</section>' for n in model_names)
    p = result["partitions"]
    test = metrics[model_names[0]]
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Anomaly Detection — synthetic evaluation</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;background:#edf2f3;color:#17303f;font:16px/1.55 system-ui,sans-serif}}
main{{max-width:1100px;margin:auto;padding:36px 24px}} h1{{font-size:32px;margin:0 0 8px}} h2{{font-size:21px;margin:0 0 12px}}
header p,section p{{margin:0 0 14px;color:#456170}} section{{background:white;border:1px solid #d0dce1;border-radius:10px;padding:22px;margin:18px 0}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:12px;margin:24px 0}}
.kpis div{{background:#dce8eb;border-radius:8px;padding:15px}} .kpis strong{{display:block;font-size:27px}}
table{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}} th,td{{padding:9px 12px;border-bottom:1px solid #dbe5e9;text-align:left}}
thead th{{background:#edf4f5}} td{{text-align:right}} thead th:not(:first-child){{text-align:right}} svg{{width:100%;height:auto}}
.legend{{display:flex;flex-wrap:wrap;gap:16px;font-size:14px}} .tp{{color:#147c6b}} .fp{{color:#b74824}} .fn{{color:#734c9d}} .threshold{{color:#a15e13}}
@media(max-width:600px){{main{{padding:16px}} section{{padding:14px;overflow-x:auto}} h1{{font-size:24px}}}}
</style></head><body><main><header><h1>Anomaly Detection</h1><p>Frozen protocol v1 — synthetic holdout comparison. Decision support demonstration only.</p></header>
<div class="kpis"><div><strong>{p['train']}</strong>Normal training</div><div><strong>{p['calibration']}</strong>Normal calibration</div><div><strong>{test['observations']}</strong>Holdout rows</div><div><strong>{test['positives']} / {_percent(test['prevalence'])}</strong>Injected anomalies</div></div>
<section><h2>Model comparison</h2><table><thead><tr><th>Metric</th><th>Statistical baseline</th><th>Isolation Forest</th></tr></thead><tbody>{''.join(summary)}</tbody></table></section>
<section><h2>Recall by injected pattern</h2><table><thead><tr><th>Pattern</th><th>Statistical baseline</th><th>Isolation Forest</th></tr></thead><tbody>{''.join(per_type)}</tbody></table></section>
<section><h2>Score timeline legend</h2><div class="legend"><span class="tp">● Detected injection</span><span class="fp">× False positive</span><span class="fn">│ Missed injection (below axis)</span><span class="threshold">– – Calibration threshold</span></div><p>Each chart has its own score scale. Time is simulated, not live.</p></section>
{charts}
<section><h2>Interpretation and limitations</h2><p>Labels identify injected patterns, not equipment faults. Both thresholds were calibrated at the normal-score 95th percentile, before looking at test predictions. Precision depends on prevalence; false positives require manual review. Median imputation can hide anomalies, especially when readings are missing. Training and calibration were entirely normal by construction. The simulation does not validate real industrial accuracy, concept drift, equipment safety, or quality decisions. Do not select or tune parameters using this holdout and present it again as independent evidence.</p></section>
</main></body></html>"""


def write_report(output: Path, result: dict) -> None:
    # Refuse overwrites, including existing directories.
    output.mkdir(parents=True, exist_ok=False)
    (output / "evaluation.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    (output / "index.html").write_text(render_html(result), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="New local report directory")
    args = parser.parse_args()
    write_report(args.output, evaluate())
    print(f"Report written: {args.output}")


if __name__ == "__main__":
    main()
