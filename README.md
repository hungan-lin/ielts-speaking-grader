# IELTS Speaking Grader

**An AI examiner for self-study: record an IELTS Speaking answer on your phone and get a band estimate with evidence and concrete fixes.**

I built this for my own IELTS preparation (target band 7.0). Speaking was my weakest skill, and there was no affordable way to get frequent, examiner-style feedback between in-person mock tests. This tool fills that gap: I record a mock answer on my iPhone, send the audio file, and get a structured report within minutes.

It runs as a **Claude Skill** (an instruction pack an AI agent follows), backed by a Python analyzer that measures what can actually be measured from audio.

---

## How it works

```
iPhone recording (.m4a)
        │
        ▼
┌───────────────────────────┐
│ 1. Speech-to-text          │  faster-whisper, word-level timestamps and confidence
└───────────────────────────┘
        │
        ▼
┌───────────────────────────┐
│ 2. Measurable signals      │  speech rate · pauses (>1s, >2s, mid-clause) · fillers per 100 words
│    (ielts_analyze.py)      │  repetitions and self-corrections · MATTR lexical variety · unclear words
└───────────────────────────┘
        │
        ▼
┌───────────────────────────┐
│ 3. Rating against the      │  4 official criteria: Fluency & Coherence, Lexical Resource,
│    public band descriptors │  Grammatical Range & Accuracy, Pronunciation; whole bands, binding rules
└───────────────────────────┘
        │
        ▼
Report: overall band · per-criterion reasoning with quoted evidence
        · corrected transcript · top 3 changes to reach the next band
```

## Key design decisions

The product thinking behind the tool:

- **Measure what can be measured, rate what must be judged.** Pauses and speech rate come from timestamps and are reliable. Grammar and vocabulary need judgment, so they are rated against the descriptors with quoted evidence, never from a single number.
- **Follow the examiner's rules, not a vibe.** Each criterion gets a whole band. A band is awarded only if *all* of its positive features are present, and memorised template answers are not credited. These rules are part of the skill, so scores aren't inflated.
- **Be honest about the data's limits.** Whisper tidies speech (it drops some "um"s and false starts), so filler counts are a floor. Pronunciation is the weakest estimate because intonation and stress can't be read from text. The report states this every time.
- **Make feedback actionable.** Every report ends with the three highest-impact changes, each shown as a before/after rewrite of the speaker's *own* sentence.
- **Work under real constraints.** In sandboxed environments where Hugging Face downloads were blocked, the analyzer falls back to a Whisper model bundled in a PyPI package, so it still runs.

## Repository layout

```
src/ielts_analyze.py   audio → transcript with pause marks, plus fluency/lexical metrics (analysis.json)
skill/SKILL.md         the full Claude Skill: workflow, rating rules, paraphrased band descriptors, report format
```

## Run the analyzer on its own

```bash
pip install faster-whisper
python3 src/ielts_analyze.py my_answer.m4a --out results/
# → results/analysis.json, results/transcript_marked.txt
```

Options: `--model small.en` (default tries `small.en`, then `base.en`, then the bundled `tiny.en` fallback). Any audio format that ffmpeg can read works.

The marked transcript shows pauses inline, e.g. `I think [1.4s] the main reason is…`, and flags low-confidence words with `(?)`.

## Limitations

- This is an **estimate** based on the public band descriptors. It is not an official score.
- Pronunciation scoring relies on intelligibility proxies, not acoustic analysis of stress and intonation.
- Short recordings (under about 1 minute) or a single test part give less reliable results.

## Built with

Python · faster-whisper (Whisper ASR) · Claude Skills (agent instructions)

Band descriptor reference: [IELTS Speaking band descriptors (official, ielts.org)](https://ielts.org/cdn/ielts-downloadable-assets/ielts-guidance-and-support/ielts-guides/ielts-speaking-band-descriptors.pdf). The skill paraphrases them and does not reproduce them.
