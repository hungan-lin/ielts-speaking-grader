---
name: "ielts-speaking-grader"
description: "Score an IELTS Speaking recording (any audio file, e.g. iPhone .m4a) against the official four-criterion band descriptors with evidence and fixes. Use for 批改口說 / 雅思口說評分 / IELTS speaking score."
---

# IELTS Speaking Grader

Grade a recorded IELTS Speaking answer the way an examiner would: four criteria,
whole bands each, evidence from the recording, then the averaged Speaking band.
The band descriptors and rating rules at the bottom of this file are binding.

## Workflow

### 1. Get the audio and the context
- Find the attached file (Glob `*` if unsure). Any format ffmpeg reads is fine.
- Infer which part(s) it is (Part 1 / 2 / 3 / full mock) and the question or cue card
  from the content. Ask only if it truly can't be inferred and it changes the rating.

### 2. Analyse the recording
Write the script in the "Analyzer script" section below, unchanged, to
`<scratch_dir>/ielts_analyze.py`, then run:
```
python3 <scratch_dir>/ielts_analyze.py <audio> --out <scratch_dir>/ielts_out
```
First run pip-installs `faster-whisper`. It tries `small.en`/`base.en` from Hugging Face
and falls back to the PyPI-bundled `tiny.en` (`meeting-noter-models`) when the network
blocks Hugging Face. Report which model was used.

Output (also in `analysis.json`):
- `transcript_marked`: transcript with pauses inline as `[1.4s]`, low-confidence words `(?)`
- speech rate / articulation rate (wpm), pauses (count, >1s, >2s, longest, mid-clause),
  fillers per 100 words, repetitions/self-corrections, MATTR lexical variety,
  low-confidence word list

### 3. Know the limits of the data (and state them in the report)
- Whisper tidies speech: it often drops "um", repeated words and false starts,
  especially the tiny model. Treat filler/repetition counts as a floor. Pauses come
  from timestamps and are more reliable.
- Pronunciation is the weakest estimate. Low-confidence words are a proxy for unclear
  words, not proof. Ignore flags on proper nouns, place names and Chinese names
  (e.g. "Hsinchu" -> "H since you" is the model's error). Intonation and stress can't be
  measured from text; rate P mainly from intelligibility and rhythm (pause pattern,
  rate), and give P a wider uncertainty.
- If the recording is short (< ~1 min) or only one part, say the estimate is less
  reliable and why.

### 4. Score each criterion
For each of FC, LR, GRA, P:
1. Start from the band the evidence most clearly fits, then test the band above: are
   all its positive features present? If any is clearly missing, stay.
2. Quote 2-4 short pieces of evidence from the transcript.
3. Give a whole band.

Rules of thumb for the metrics (not official cut-offs; the descriptors decide):
- FC: many pauses > 2 s, especially mid-clause, and slow rate (< ~100 wpm) point to <= 5.
  Long turns with pauses mainly at clause boundaries point to 7+. Check connectives:
  range vs. repeating "and / because / so".
- LR: less common items, collocations, idioms, paraphrase, wrong word choices. MATTR is
  a weak signal only.
- GRA: share of error-free sentences; range (relative clauses, conditionals, passives,
  tense variety); basic errors (agreement, tense, articles). The transcript may have
  hidden or corrected some errors.
- P: see limits above.

### 5. Overall band
Mean of the four whole-band scores, rounded per rule 8 below. Show the raw mean.

## Report format (reply in Traditional Chinese; evidence stays in English)

1. 總分: Speaking band X.X (FC a / LR b / GRA c / P d, mean = ...), one line on
   reliability (model used, length, parts covered).
2. 逐項評分: per criterion - band, why this band and not the next one up (name the
   missing descriptor feature), quoted evidence.
3. 逐字稿: the marked transcript, grammar/word-choice errors corrected inline as
   `~~wrong~~ -> right`.
4. 提升到下一級的三件事: the three highest-impact changes, each with a before/after
   example from their own answer.
5. One-line caveat: estimate based on public descriptors, not an official examiner score.

Be direct and specific. Don't inflate: if the evidence says 6, say 6.

---

# IELTS Speaking band descriptors and rating rules

Paraphrased from the official public descriptors (ielts.org, current version).
Official wording: https://ielts.org/cdn/ielts-downloadable-assets/ielts-guidance-and-support/ielts-guides/ielts-speaking-band-descriptors.pdf

## Rating rules (apply all)
1. Four equally weighted criteria: Fluency and Coherence (FC), Lexical Resource (LR),
   Grammatical Range and Accuracy (GRA), Pronunciation (P).
2. Each criterion gets a whole band (0-9).
3. A candidate must fully show the positive features of a band to get it.
4. Rate the average performance across all parts heard.
5. Criteria are independent (LR 7 with FC 5 is normal).
6. Ideas and opinions are not scored, only language.
7. Memorised/rehearsed chunks are not credited as evidence of range. Signs: sudden jump
   in fluency and sophistication, generic speech that doesn't answer the question,
   template openers.
8. Speaking band = mean of the four criteria in whole or half bands, using the IELTS
   convention: .25 rounds up to .5, .75 rounds up to the next whole band.

## Band-by-band (paraphrased)

### Band 9
- FC: Fluent; repetition/self-correction very rare; hesitation only for content. Topics fully, coherently developed.
- LR: Total flexibility, precise in every context; idiomatic language natural and accurate.
- GRA: Precise and accurate at all times apart from native-speaker-type slips.
- P: Full range of features; flexible connected speech throughout; effortlessly understood; accent no effect.

### Band 8
- FC: Fluent; very rare repetition or self-correction; occasional hesitation to find words, mostly content-related. Coherent, relevant development.
- LR: Wide, flexible resource; less common/idiomatic items used skilfully with occasional slips; effective paraphrase.
- GRA: Wide range used flexibly; most sentences error-free; occasional inappropriacies and a few basic errors.
- P: Wide range; sustained rhythm; flexible stress and intonation with occasional lapses; easily understood; minimal accent effect.

### Band 7
- FC: Long turns without noticeable effort. Some hesitation, repetition or self-correction, often mid-sentence, showing difficulty accessing language, but coherence kept. Discourse markers and cohesive features used flexibly.
- LR: Flexible across topics; some less common/idiomatic items with awareness of style and collocation, some inappropriacies; effective paraphrase.
- GRA: Range of structures used flexibly; error-free sentences frequent; simple and complex used effectively; some errors and a few basic errors remain.
- P: All positive features of 6 and some, but not all, of 8.

### Band 6
- FC: Willing to speak at length; coherence may be lost at times through hesitation, repetition or self-correction. Range of connectives, not always appropriate.
- LR: Enough to discuss topics at length; some inappropriate choices but meaning clear; paraphrase generally successful.
- GRA: Mix of short and complex forms with limited flexibility; errors frequent in complex structures but rarely impede communication.
- P: Range of features, variable control. Chunking generally fine; rhythm may suffer from weak stress-timing or speaking too fast. Intonation/stress effective at times but not sustained. Occasional mispronunciation; generally understood without much effort.

### Band 5
- FC: Usually keeps going but relies on repetition, self-correction and/or slow speech; mid-sentence hesitation for basic words/grammar; overuses some connectives. Simple language fluent, complex causes disfluency.
- LR: Enough for familiar and unfamiliar topics with little flexibility; paraphrase attempted, not always successful.
- GRA: Basic forms fairly well controlled; complex structures attempted but limited, often wrong, may need reformulating.
- P: All positive features of 4 and some, but not all, of 6.

### Band 4
- FC: Can't keep going without noticeable pauses; slow; frequent repetition and self-correction; same connectives; some breakdowns in coherence.
- LR: Enough for familiar topics, basic meaning only on unfamiliar; frequent word-choice errors; rarely paraphrases.
- GRA: Basic forms, some short error-free utterances; subordinate clauses rare; short turns, repetitive structures, frequent errors.
- P: Limited range; frequent rhythm lapses; limited intonation/stress control; frequent mispronunciation; listener needs effort; some patches unintelligible.

### Band 3
- FC: Frequent, sometimes long pauses for words; little linking; often fails to convey a basic message.
- LR: Simple vocabulary, mostly personal information.
- GRA: Basic forms attempted with numerous errors except memorised utterances.
- P: Some features of 2 and some, but not all, of 4.

### Band 2
- FC: Long pauses before nearly every word; little communicative value.
- LR: Isolated words or memorised utterances.
- GRA: No evidence of basic sentence forms.
- P: Mostly mispronounced; often unintelligible.

### Band 1: no communication possible. Band 0: did not attend / no rateable response.

## Test format
- Part 1 (4-5 min): short questions on familiar topics.
- Part 2 (3-4 min): 1 min preparation, then 1-2 min talk on a cue card.
- Part 3 (4-5 min): abstract discussion linked to Part 2.
- Whole test 11-14 min. A Part 2-only or single-answer recording gives a less reliable
  estimate, especially for FC and LR on unfamiliar/abstract topics; say so.

---

# Analyzer script (write to ielts_analyze.py exactly as below)

```python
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
```