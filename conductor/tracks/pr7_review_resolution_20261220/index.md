# PR 7 review resolution

Issue and pull request: <https://github.com/edithatogo/ginsim/pull/7>.

## Scope

Resolve the original review and subsequent automated findings, reconcile current
`main`, and verify the resulting source before an ordinary merge. Corrections
preserve the established model equations and parameter conventions; no new game
representations or solvers are introduced.

## Implementation

- [x] Inventory all inline threads and review summaries, including outdated findings.
- [x] Remove generated output, machine state and internal material from the Git index.
- [x] Restore citation metadata and reconcile public Conductor context.
- [x] Correct policy comparison, trajectory selection, dashboard caching and logging behavior.
- [x] Reconcile CI coverage, interpreter and hook contracts with current `main`.
- [x] Correct Markdown hook argument parsing and validate all tracked Markdown files.
- [x] Preserve positive adverse-selection pressure and pair optimizer losses with their evaluated parameter states.
- [x] Subtract research losses from stakeholder scores and accumulate Delphi adjustments from the preceding round.
- [x] Create manuscript output directories explicitly, including on a clean checkout.
- [x] Run the broad applicable suite, reference validation and focused regressions.

## Local validation on 20 December 2026

The broad non-remote suite passed with **281 passed, 3 existing skips and no
failures**, measuring **74.88% source coverage** against the unchanged 45% threshold.
The run includes the policy, taper, cache, logging, optimizer, stakeholder and
manuscript-output regressions. Source/test hashes were unchanged during the run.

The exact six-file `quality_gate.PYTEST_ARGS` subset independently passed with
**48 passed, no skips and 49.56% source coverage**, also enforcing the 45%
threshold and generating its own coverage XML. The two runs measured 1,866 and
1,235 covered lines respectively out of 2,492 source lines. All 171 Python file
hashes remained unchanged through both runs.

Ruff 0.17.7 lint and formatting checks passed across 171 Python files. Pyright
1.1.414 reported no errors or warnings. Reference validation scanned 189 files
and found 33 canonical references, 11 resolved keys, no unresolved keys and no
broken aliases. The BibTeX validator accepted 23 entries. Corrected
markdownlint-cli 0.33.0 argument handling checked all 36 tracked Markdown files
without violations, retaining the existing MD013 exception only.

Local scientific tests used Python 3.12.16 in a bounded environment that reused
runtime-provided scientific libraries. This is functional evidence, not a claim
that the complete locked dependency environment or every supported interpreter
has been qualified. All 136 dependency versions from the integrated `main` are
retained in the regenerated lock.

## Hosted qualification and merge record

GitHub-hosted checks on candidate `98366cdb1a6d78d37b74366aa96ae6b56c72ac0e`
remained queued without assigned runners during local validation. The inherited
self-hosted offline-security job also remained queued, and the inherited
merge-conflict observer reported a startup failure without executing jobs. These
states are not passing test evidence. The Python 3.11–3.15 matrix, browser smoke,
container build and isolated coverage publication remain enabled.

The pull request records the final published commit, individual review replies,
thread resolutions, live check conclusions and the eventual merge event. An
ordinary squash merge keeps the removed branch-only artifacts out of `main`'s
ancestry without rewriting the published branch history.

Local artifacts remain ignored. Removing files from the current tree does not
rewrite previously published Git history. External registry identifiers require
provider evidence; the unverified example DOI has been removed from citation metadata.
