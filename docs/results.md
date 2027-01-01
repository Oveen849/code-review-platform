# Fix verification experiment

Setup: 37 usable SecMutBench originals, gemini-3.5-flash-lite,
one run. The AI was told the vulnerability type.

## Original results
| | Tests pass | Tests fail |
|---|---|---|
| Static pass | 29 | 2 |
| Static fail | 3 | 3 |

## Manual review (8 cases: all test failures and disagreements)
- Insecure or incomplete fixes: 3 (filename, two SSRF)
- Test setup false failures: 2 (os.getenv not seen by mock)
- All 6 static rejections were caused by unrelated warnings
  (missing timeout, or 0.0.0.0 in a block list)

## Limitations
- The 29 fixes passing both checks were not reviewed by hand
- Small, AI-assisted benchmark; one model and one run
- Review done with AI help; needs an independent reviewer