#!/usr/bin/env python3
# IELTS Speaking recording analyzer. Usage: python3 ielts_analyze.py <audio> [--out DIR] [--model NAME]
import argparse, json, os, re, subprocess, sys
from collections import Counter

def ensure(pkg, import_name=None):
    try:
        __import__(import_name or pkg)
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q",
                        "--break-system-packages", pkg], check=False)

ensure("faster-whisper", "faster_whisper")
from faster_whisper import WhisperModel  # noqa: E402

def load_model(preferred):
    for name in [preferred] if preferred else ["small.en", "base.en"]:
        try:
            return WhisperModel(name, device="cpu", compute_type="int8"), name
        except Exception:
            pass
    ensure("meeting-noter-models", "meeting_noter_models")
    import meeting_noter_models
    path = os.path.join(os.path.dirname(meeting_noter_models.__file__), "model")
    return WhisperModel(path, device="cpu", compute_type="int8"), "tiny.en (bundled fallback)"

# A disfluent prompt nudges Whisper to keep fillers instead of cleaning them up.
VERBATIM_PROMPT = ("Umm, let me think, uh... I mean, like, hmm. Well, er, you know, "
                   "I- I think it's, um, kind of, uh, hard to say.")
FILLERS = {"um", "umm", "uh", "uhh", "er", "erm", "hmm", "mm", "ah", "eh"}
SOFT_FILLERS = ["you know", "i mean", "kind of", "sort of", "like"]
PAUSE_MIN = 0.4

def norm(w):
    return re.sub(r"[^a-z']", "", w.lower())

def analyze(audio, model_name=None):
    model, used = load_model(model_name)
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", audio, "-ac", "1",
                          "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    pcm = np.frombuffer(raw, dtype=np.float32)
    segments, info = model.transcribe(
        pcm, language="en", word_timestamps=True, beam_size=5,
        initial_prompt=VERBATIM_PROMPT, condition_on_previous_text=False,
        vad_filter=False, temperature=0.0)

    words, seg_texts = [], []
    for s in segments:
        seg_texts.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()})
        for w in (s.words or []):
            words.append({"w": w.word.strip(), "s": w.start, "e": w.end, "p": w.probability})
    if not words:
        return {"error": "no speech recognised", "model": used}

    total = info.duration
    span = words[-1]["e"] - words[0]["s"]

    pauses = []
    for a, b in zip(words, words[1:]):
        gap = b["s"] - a["e"]
        if gap >= PAUSE_MIN:
            boundary = bool(re.search(r"[.?!,;:]$", a["w"]))
            pauses.append({"at": round(a["e"], 2), "len": round(gap, 2),
                           "after": a["w"], "before": b["w"],
                           "type": "clause boundary" if boundary else "mid-clause"})
    pause_time = sum(p["len"] for p in pauses)
    phonation = max(span - pause_time, 1e-6)

    tokens = [norm(w["w"]) for w in words]
    content = [t for t in tokens if t and t not in FILLERS]
    n = len(content)
    filler_hits = Counter(t for t in tokens if t in FILLERS)
    text_l = " " + " ".join(tokens) + " "
    soft = {f: text_l.count(" " + f + " ") for f in SOFT_FILLERS}

    reps = [content[i] for i in range(1, n) if content[i] == content[i - 1]]
    reps += [" ".join(content[i - 1:i + 1]) for i in range(3, n)
             if content[i - 1:i + 1] == content[i - 3:i - 1]]
    cut_offs = [w["w"] for w in words if w["w"].endswith("-")]

    low_conf = [{"word": w["w"], "t": round(w["s"], 1), "prob": round(w["p"], 2)}
                for w in words if w["p"] < 0.5 and norm(w["w"]) not in FILLERS]

    win = 50
    if n >= win:
        mattr = sum(len(set(content[i:i + win])) / win for i in range(n - win + 1)) / (n - win + 1)
    else:
        mattr = len(set(content)) / max(n, 1)

    out, prev = [], None
    for w in words:
        if prev is not None and w["s"] - prev["e"] >= PAUSE_MIN:
            out.append(f"[{w['s'] - prev['e']:.1f}s]")
        tok = w["w"]
        if w["p"] < 0.5 and norm(tok) not in FILLERS:
            tok = f"{tok}(?)"
        out.append(tok)
        prev = w

    m = lambda x: round(float(x), 2)
    return {
        "model": used,
        "audio_seconds": m(total),
        "speech_span_seconds": m(span),
        "word_count": n,
        "speech_rate_wpm": m(n / span * 60) if span else 0,
        "articulation_rate_wpm": m(n / phonation * 60),
        "pauses": {
            "count": len(pauses),
            "per_minute": m(len(pauses) / span * 60) if span else 0,
            "over_1s": int(sum(p["len"] >= 1 for p in pauses)),
            "over_2s": int(sum(p["len"] >= 2 for p in pauses)),
            "mid_clause": int(sum(p["type"] == "mid-clause" for p in pauses)),
            "longest": sorted(pauses, key=lambda p: -p["len"])[:8],
            "share_of_time": m(pause_time / span) if span else 0,
        },
        "fillers": {"hesitation": dict(filler_hits),
                    "hesitation_per_100w": m(sum(filler_hits.values()) / max(n, 1) * 100),
                    "phrases_check_in_context": {k: v for k, v in soft.items() if v}},
        "repetition_selfcorrection": {"count": len(reps) + len(cut_offs),
                                      "examples": (reps + cut_offs)[:15]},
        "lexical": {"unique_words": len(set(content)), "mattr_50": m(mattr)},
        "low_confidence_words": low_conf[:40],
        "low_confidence_share": m(len(low_conf) / max(n, 1)),
        "segments": seg_texts,
        "transcript_marked": " ".join(out),
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--out", default=".")
    ap.add_argument("--model", default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    r = analyze(a.audio, a.model)
    with open(os.path.join(a.out, "analysis.json"), "w") as f:
        json.dump(r, f, ensure_ascii=False, indent=2, default=float)
    if "error" in r:
        print(json.dumps(r)); sys.exit(1)
    with open(os.path.join(a.out, "transcript_marked.txt"), "w") as f:
        f.write(r["transcript_marked"])
    summary = {k: v for k, v in r.items() if k not in ("segments", "transcript_marked", "low_confidence_words")}
    summary["pauses"] = {k: v for k, v in r["pauses"].items() if k != "longest"}
    print(json.dumps(summary, ensure_ascii=False, indent=2, default=float))
    print("\n--- marked transcript ---\n" + r["transcript_marked"])

if __name__ == "__main__":
    main()
