# Python support qualification: 17 December 2026

## Scope and support contract

PR #34 originally replaced the Python 3.11/3.12 support range with Python 3.15
only, while the locked scientific dependencies and CI still targeted the older
interpreters. This candidate preserves the established lower bound and extends
`requires-python` to `>=3.11,<3.16`. The main CI matrix and local nox test matrix
cover Python 3.11, 3.12, 3.13, 3.14 and 3.15. AppTest and browser qualification
retain their existing Python 3.12 checks and add separate Python 3.15 checks.
The existing Docker and hosted-dashboard configuration stays on Python 3.11.
No model, assumption, calibration, evidence register or policy claim changes.

The candidate is reconciled with main
`5daf18a8e4e99451e67d73b2c8dd2357d1c999ff`, including the merged dependency and
container fixes. Its receiving commit preserves the original PR history and
current main as parents. No history rewrite or force push is needed.

## Dependency and build repair

Native uv 0.13.15 generated a universal 136-record lock for the expanded range.
The scientific stack now selects numba 0.68.1 and llvmlite 0.50.0; JAX/JAXlib
0.10.2 cover Python 3.11 and 0.12.1 cover the newer interpreter lanes. The
Python 3.15 production environment uses distrax 0.1.9, numpyro 0.22.0,
equinox 0.13.8, optax 0.2.9, chex 0.1.92 and quantecon 0.13.1.
The existing nightly dependency remains explicit at
`tfp-nightly==0.26.0.dev20261216`; it is not described as a stable release.

The CPython 3.15 dm-tree 0.1.10 source build requires CMake. The manifest adds
`cmake==3.31.10` only to that package's isolated build dependencies, using uv's
[documented augmentation mechanism](https://docs.astral.sh/uv/concepts/projects/config/#augmenting-build-dependencies).
Build isolation remains enabled. CMake is not a runtime dependency. A second
minimal CPython 3.15.2 project exercised this exact build-dependency setting
without a preinstalled CMake command: dm-tree built, its runtime check passed,
and native pip check passed for the five installed runtime packages.

After dashboard packages are installed, CI reapplies the locked project packages
without removing dashboard extras, runs `uv pip check`, and asserts the actual
interpreter against the matrix value. Tests then run with `--locked --no-sync`.
This prevents an automatically selected interpreter or a dashboard dependency
upgrade from silently changing the environment being qualified. The existing
Streamlit 1.55.0 minimum check and test/coverage gates remain in place.

Lock SHA-256:
`3e9045c291d20171614092735cb040bc5893ae0496833a4a9bcfa50b29f92fd3`.

## Observed native evidence

A clean Linux x86_64 CPython 3.15.2 production environment installed 68 packages
successfully, including the dm-tree source build with CMake 3.31.10. Native
`uv pip check` passed. Imports passed for JAX, JAXlib, numba, NumPyro, Optax,
JAXopt, distrax, Equinox, chex, quantecon, SciPy, Polars and Hydra.

A CPU JIT execution returned the independently expected integer-square vector
`[0,1,4,9]`, and `Normal(0,1).log_prob(0)` matched
`-0.9189385332046727` at relative tolerance `1e-6`. These are bounded runtime
smoke checks, not model calibration or scientific validation.

The final universal lock's selected Python 3.15/Linux production closure was
compared to the installed probe: all 68 distribution names and versions matched,
with no missing, extra or different identities. `uv lock --check` passed on the
final lock. Workflow YAML parsed and `git diff --check` passed.

## Remaining acceptance work

- All five complete scientific CI lanes must pass on the published candidate.
- Existing Python 3.12 and new Python 3.15 AppTest, minimum-Streamlit and browser
  checks must pass on the same head.
- Privacy, pre-commit and the unchanged Python 3.11 container qualification must
  pass, with review findings resolved before the normal merge.
- The local production probe does not replace those full project and application
  checks. Its temporary package environment was removed after retaining evidence
  because the shared executor was short of disk space.

No current-head full pytest, AppTest, browser, deployment or scientific acceptance
is claimed by this record. Hosted qualification and the receiving revision remain
separate evidence.

## Review follow-up: minimum-version profile and lint

The preceding sections record the initial receiving candidate. On parent
`16118ad5efc0b886b5a62421f5513138effb4ba0`, all five hosted Python 3.11–3.15
scientific lanes passed 216 tests with three skips before encountering the same
two Ruff findings. Both current-version AppTest lanes passed seven tests before
the minimum-version dependency check failed.

The follow-up adds parentheses around an intentionally concatenated report
string and uses the configured `datetime as dt` alias. AST comparison, after
normalizing that alias, confirms both scripts retain their original behavior.
The project manifest, universal lock, model code, assumptions and deployed Python
version are unchanged.

The Streamlit 1.55 compatibility profile now resolves the existing project and
dashboard requirements together. It retains `uv pip check`, explicit Python and
Streamlit version assertions, and the real AppTest suite. The production lock
continues to govern the current-version profile and scientific lanes. Reapplying
it inside the minimum-version profile would reintroduce Pillow 13, which is
incompatible with Streamlit 1.55; resolving only Streamlit would instead leave
the current ReportLab incompatible with the older Pillow. The joint resolution
selected ReportLab 5.1.0 and Pillow 12.3.0 within the existing declared ranges.
Neither selection changes the production lock or adds a production version cap.

On Linux CPython 3.12.16, the locked current-version environment and dashboard
dependencies passed consistency checks, the complete configured pytest command
passed 216 tests with three skips, and the existing quality gate passed Ruff
0.17.7 and Pyright 1.1.414. That run reported 68.99% coverage; no coverage setting
was changed. The modified scripts also passed the formatter check. The actual
updated minimum-version workflow script then passed dependency consistency,
both version assertions, and all seven AppTests with Streamlit 1.55.0.

Initial local full-test and type-check attempts were terminated before completion
during shared-executor resource pressure. Those attempts are not passing
evidence. After completed, unrelated task-owned environments were retired, the
full test suite and quality gate passed under the same resource limits.

The full-suite execution used tree
`c21a42c758371ffdde7a751b66dd491b7c5248fa`; the subsequent minimum-profile-only
workflow refinement was executed at tree
`e28c9008a2a4710f4767ed3daef1a96bdf165251`. Runtime, test, manifest and lock blobs
are identical between those trees. This final documentation addition does not
change those qualified inputs. Fresh hosted scientific, AppTest, browser,
privacy, pre-commit and container results remain required on the published
revision before merge. These checks do not establish scientific or policy
acceptance.
