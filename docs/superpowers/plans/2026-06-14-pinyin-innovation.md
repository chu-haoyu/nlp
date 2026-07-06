# Pinyin Innovation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add three course-design innovations: continuous pinyin input, proper-noun boosting, and user correction learning.

**Architecture:** Keep the current Bigram/Viterbi decoder as the core. Add pinyin segmentation before decoding, add a small proper-noun lexicon as runtime candidates with score bonuses, and persist user-selected corrections into a lightweight JSONL file used as additional boosted candidates.

**Tech Stack:** Python standard library, existing Flask backend, existing HTML/CSS/JS frontend, existing model JSON.

---

### Task 1: Continuous Pinyin Parsing

**Files:**
- Modify: `src/pinyin_utils.py`
- Test: `tests/test_pinyin_utils.py`

- [ ] Add tests showing `parse_user_pinyin("meizhiyuanguolicheng")` returns `["mei", "zhi", "yuan", "guo", "li", "cheng"]`, and spaced input still works.
- [ ] Run `python -m unittest tests.test_pinyin_utils` and verify the continuous-input test fails before implementation.
- [ ] Implement legal pinyin syllable segmentation with dynamic programming and longest-token tie breaking.
- [ ] Re-run `python -m unittest tests.test_pinyin_utils`.

### Task 2: Proper Noun Runtime Candidates

**Files:**
- Create: `data/proper_nouns.txt`
- Modify: `src/converter.py`
- Test: `tests/test_converter_innovations.py`

- [ ] Add tests building a tiny model where normal Bigram output prefers `没志愿历过程`, then assert proper-noun boosting returns `美汁源果粒橙`.
- [ ] Run `python -m unittest tests.test_converter_innovations` and verify the test fails before implementation.
- [ ] Load `data/proper_nouns.txt` entries as extra candidates with pinyin, category, and boost.
- [ ] Apply a bounded proper-noun bonus in `_transition_score`.
- [ ] Re-run `python -m unittest tests.test_converter_innovations`.

### Task 3: User Correction Learning

**Files:**
- Modify: `src/converter.py`
- Modify: `web_app.py`
- Modify: `static/app.js`
- Modify: `templates/index.html`
- Test: `tests/test_converter_innovations.py`

- [ ] Add tests proving a learned correction overrides a poor model choice for the same pinyin input.
- [ ] Run `python -m unittest tests.test_converter_innovations` and verify the test fails before implementation.
- [ ] Add `learn_correction(pinyin, sentence)` to persist JSONL correction entries.
- [ ] Add `/api/learn` endpoint and candidate click buttons in the UI.
- [ ] Re-run `python -m unittest tests.test_converter_innovations`.

### Task 4: Documentation And Verification

**Files:**
- Modify: `README.md`

- [ ] Document the three innovations and demo commands.
- [ ] Run unit tests.
- [ ] Run the demo test script if dependencies are available; otherwise report the missing dependency.
