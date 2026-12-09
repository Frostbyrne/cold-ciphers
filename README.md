# cold-ciphers

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25011764.svg)](https://doi.org/10.5281/zenodo.25011764)

**Rigorous, reproducible tests and machine-readable corpora for four lesser-studied unbroken ciphertexts:** the Ricky McCormick notes (FBI, 1999), the Tamam Shud / Somerton Man code (1948), the D'Agapeyeff cipher (1939) and the Shugborough inscription.

Write-up: **https://frostbyrne.github.io/cold-ciphers/**

No decipherment is claimed. Every claim below comes with code, a null model and a power calibration. Negative results are reported as such.

## Headline results

- **McCormick notes: first line-aligned machine-readable transcription with per-glyph uncertainty** (`data/mccormick_consensus.json` / `.tsv`).
  - 848 glyph slots, 49 flagged uncertain.
  - Two blind independent readers agree on 96.2% of characters; every disagreement was then adjudicated.
- **McCormick: simple substitution of English is rejected.** A calibrated solver recovers encrypted held-out English 10/10 at the same length, yet scores the notes far outside the English range. The text is strongly depleted in A/I/O/U.
- **Tamam Shud: initial-letter source search over 2.7 billion words (38,047 documents, all of Project Gutenberg English)**, with positive controls and 100 permutation controls per line. No line or variant has an exact match or any match beyond chance (all Bonferroni p=1).
- **Tamam Shud: power analysis.** Order-based initialism tests have only ~9–16% power at the code's line lengths. An exact source match of 10 or more letters would be decisive in a corpus of 3 billion words.
- **D'Agapeyeff: replication plus two new negative results.**
  - Replication: one-to-one Polybius substitution of English, French or German, with any letter-level transposition, is rejected (p≈2×10⁻⁴ for English).
  - New: the "English-like" offset-1 pairing is a shuffling artifact.
  - New: row and column digits are dependent (p<5×10⁻⁵), which excludes separate-stream fractionation.
- **Shugborough: OUOSVAVV is non-identifiable from internal evidence.** The information argument gives roughly 10²² consistent 8-word expansions (from literary Latin).

## Layout

```
data/      ciphertexts, transcriptions (CC0), variant-aware Tamam Shud corpus, quadgram table
src/       all analysis code (Python + C)
results/   JSON/TXT outputs of every test
docs/      GitHub Pages write-up
.github/   Actions workflow for the 52-shard Gutenberg search
```

## Reproduce

See the "Reproduce" section of the write-up (`docs/index.md`). Heavy compute (the Gutenberg search) runs on GitHub Actions: `gh workflow run tamam_search.yml`, then `python3 src/ts_aggregate.py <artifact_dir>`.

## Licence and citation

The code is MIT; data and transcriptions are CC0. See `CITATION.cff`. Corrections are welcome as issues, especially re-readings of glyphs in the McCormick transcription.
