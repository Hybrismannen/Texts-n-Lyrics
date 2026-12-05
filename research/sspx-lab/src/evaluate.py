"""Point-metric evaluation scaffold; no scientific gate is certified."""
import hashlib
import json
import sys
import platform
from pathlib import Path
from contracts import DIMS, validate_cases

def ratio(n, d):
    return n / d if d else None

def score(gold, predictions, threshold=0.5):
    if type(threshold) not in (int, float) or not 0 <= threshold <= 1:
        raise ValueError("invalid threshold")
    g, p = validate_cases(gold, predictions)
    output = {}
    for d in DIMS:
        tp = tn = fp = fn = ap = an = unknown = 0
        squared = []
        for cid, r in g.items():
            y, q = r["labels"][d], p[cid]["probabilities"][d]
            if y is None:
                unknown += 1
                continue
            if q is None:
                if y: ap += 1
                else: an += 1
                continue
            squared.append((q-y)**2)
            pred = q >= threshold
            if y and pred: tp += 1
            elif y: fn += 1
            elif pred: fp += 1
            else: tn += 1
        pos, neg = tp+fn+ap, tn+fp+an
        sens, spec = ratio(tp,pos), ratio(tn,neg)
        output[d] = dict(tp=tp,tn=tn,fp=fp,fn=fn,abstain_positive=ap,abstain_negative=an,
            unknown_gold=unknown,positive=pos,negative=neg,
            coverage=ratio(tp+tn+fp+fn,pos+neg),
            sensitivity=sens,specificity=spec,precision=ratio(tp,tp+fp),
            f1=ratio(2*tp,2*tp+fp+fn+ap),balanced_accuracy=(sens+spec)/2 if sens is not None and spec is not None else None,
            selective_sensitivity=ratio(tp,tp+fn),selective_specificity=ratio(tn,tn+fp),
            brier_selective=ratio(sum(squared),len(squared)))
    return output

def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: evaluate.py GOLD.json PREDICTIONS.json")
    gb, pb = (Path(s).read_bytes() for s in sys.argv[1:])
    g, p = json.loads(gb), json.loads(pb)
    result = dict(status="POINT_METRICS_ONLY_NOT_GATE_PASS",python=platform.python_version(),
        gold_sha256=hashlib.sha256(gb).hexdigest(),predictions_sha256=hashlib.sha256(pb).hexdigest(),
        threshold=0.5,dimensions=score(g,p))
    print(json.dumps(result, indent=2, allow_nan=False))
if __name__ == "__main__":
    main()
