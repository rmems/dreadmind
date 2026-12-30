# Dreadmind contributor notes

Dreadmind studies four agents making decisions under scarcity. The [original pursuit-director guide](https://github.com/rmems/dreadmind/blob/1639a5b1278419714ca45124df399d3d721af9ae/CLAUDE.md) is archived. The current experiment lives in `dreadmind.py`.

- Run `python -m unittest` locally with Python 3.10 or newer.
- Keep observations private, settle actions simultaneously and conserve rations. Reject illegal actions before emitting any trace.
- Preserve the paired conditions and label fixture runs explicitly. Keep narration and graphics outside the decision rules.
- Keep `.github/workflows/claude.yml` restricted to its existing review and comment role. Do not run repository code, tests, builds or toolchain installation in that workflow while its subscription token is available.
