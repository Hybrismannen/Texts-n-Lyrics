"""SSPx Lab v0.1 interfaces. Not a classifier."""
import math

DIMS = tuple(f"D{i}" for i in range(1, 11))

def validate_cases(gold, predictions):
    """Enforce exact IDs and explicit labels. No implicit negatives or guesses."""
    def index(rows):
        if not isinstance(rows, list) or not rows:
            raise ValueError("nonempty list required")
        out = {}
        for r in rows:
            cid = r.get("case_id")
            if not isinstance(cid, str) or not cid or cid in out:
                raise ValueError("missing/duplicate case ID")
            out[cid] = r
        return out
    g, p = index(gold), index(predictions)
    if g.keys() != p.keys():
        raise ValueError("gold/prediction ID mismatch")
    for cid, row in g.items():
        labels = row.get("labels", {})
        probs = p[cid].get("probabilities", {})
        if set(labels) != set(DIMS) or set(probs) != set(DIMS):
            raise ValueError("every dimension must be explicit")
        for d in DIMS:
            y, q = labels[d], probs[d]
            if y is not None and (type(y) is not int or y not in (0, 1)):
                raise ValueError("gold must be 0, 1, null")
            if q is not None and (type(q) not in (float, int) or not math.isfinite(q) or not 0 <= q <= 1):
                raise ValueError("probability must be finite in [0,1] or null")
        if row.get("modality") == "text" and (labels["D9"] is not None or probs["D9"] is not None):
            raise ValueError("text-only D9 must be unknown/abstain")
    return g, p

def validate_split(rows):
    """Strict family/document grouping; external author and speaker holdouts.
    Same lemma can occur in ordinary split; disjoint lemma challenge checks separately.
    """
    seen = {}
    for r in rows:
        split = r["split"]
        if split not in ("DEV", "CAL", "LOCKED_TEST"):
            raise ValueError("invalid split")
        for key in ("work_family", "document_id", "pair_id", "external_author", "speaker_id"):
            value = r.get(key)
            if value is None:
                if key in ("work_family", "document_id"):
                    raise ValueError("required group missing")
                continue
            group = (key, value)
            if group in seen and seen[group] != split:
                raise ValueError(f"group leakage: {key}")
            seen[group] = split
    return True

def validate_adapter_output(dimension, output, modality):
    if dimension not in DIMS:
        raise ValueError("unknown dimension")
    q = output.get("probability")
    if not output.get("revision") or "probability" not in output:
        raise ValueError("revision/probability required")
    if q is None:
        if not output.get("abstention_reason"):
            raise ValueError("abstention needs reason")
    elif type(q) not in (int, float) or not math.isfinite(q) or not 0 <= q <= 1 or not output.get("evidence"):
        raise ValueError("valid probability and evidence required")
    if dimension == "D9" and modality == "text" and q is not None:
        raise ValueError("D9 unavailable for text only")
    return True
