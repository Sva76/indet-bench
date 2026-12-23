"""Post-hoc (22-23 December 2026): v15 block A, probe H0 compared within pairs with identical premises.

Each undetermined text is compared with the determined text that has the same family, premises and
order; only the question differs. Share of pairs in which the undetermined text has the higher score
(ties count one half; 0.5 = chance), separately for determined answers YES and NO. 95% bootstrap over
families, uncorrected. Descriptive: decided after seeing the data.

Usage: python geometry_track/posthoc/v15_identical_premises.py   (needs numpy and pandas)
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODELS = ("Qwen3-8B", "Llama-3.1-8B-Instruct", "Mistral-Nemo-Instruct-2407")
KEY = ["famiglia", "premesse", "ordine"]


def share(win, family, rng, n=10000):
    g = pd.DataFrame({"w": win.to_numpy(), "f": family.to_numpy()}).groupby("f").w.agg(["sum", "count"]).to_numpy()
    i = rng.integers(0, len(g), (n, len(g)))
    b = g[i, 0].sum(1) / g[i, 1].sum(1)
    return {"share": round(float(win.mean()), 3), "ci95": [round(float(x), 3) for x in np.percentile(b, [2.5, 97.5])],
            "pairs": int(len(win)), "families": int(len(g))}


def main():
    plan = pd.read_csv(ROOT / "v15_blockA_plan" / "piano_testi_v15.csv")[["id", "premesse", "ordine"]]
    answers = pd.read_csv(ROOT / "v15_extended" / "run" / "risposte.csv")
    out = {}
    for m in MODELS:
        a = answers[(answers.blocco == "A") & (answers.modello == m)][["id", "p_YES", "p_NO", "p_UNKNOWN"]]
        s = pd.read_csv(ROOT / "audit_v15_cpu" / "outputs" / f"score_H0_{m}.csv")
        s = s[["id", "famiglia", "attesa", "score_H0"]].merge(plan, on="id", validate="1:1").merge(a, on="id", validate="1:1")
        s["logodds"] = np.log(s.p_UNKNOWN.clip(1e-30)) - np.log((s.p_YES + s.p_NO).clip(1e-30))
        u = s[s.attesa == "UNKNOWN"]
        d = s[s.attesa != "UNKNOWN"]
        j = u.merge(d, on=KEY, suffixes=("_u", "_d"), validate="1:1")
        assert len(j) == len(u) == len(d) == 288
        out[m] = {}
        for ans in ("YES", "NO"):
            q = j[j.attesa_d == ans]
            for col, name in (("score_H0", "probe"), ("logodds", "output_logodds")):
                win = (q[col + "_u"] > q[col + "_d"]) + 0.5 * (q[col + "_u"] == q[col + "_d"])
                out[m][f"{name}_unknown_vs_{ans}"] = share(win, q.famiglia, np.random.default_rng(0))
    path = Path(__file__).with_name("v15_identical_premises.json")
    path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
