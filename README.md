# auto-pull

A Cylc 8 workflow that pulls updates into `~/rose-meta-github/um_meta` and
`~/rose-meta-github/jules` on the hour (UTC). Pulls are fast-forward only and
will fail rather than merge divergent history. Git authentication must work
without interactive prompts, and each checkout must have a configured upstream.
Each task waits for its previous cycle to start; separate queue limits prevent
overlapping pulls of the same checkout while allowing both repositories to run
at the same time.
The task logs show a message before each pull and Git's verbose output,
including fetch details even when the checkout is already up to date.

The `EXPT_CALENDAR` and `EXPT_BASIS` template variables default to
`gregorian` and `now`. Set them with Cylc's `--set` option if a different
calendar or initial cycle point is needed. The workflow requires a
date-time calendar for its wall-clock trigger. The first cycle is at or
after the initial cycle point.

Set `RESUB` in `flow.cylc` to change the cycle interval and workflow duration
together. It is an amount and ISO 8601 unit, defaulting to `(1, 'D')` for one
day; for example, `(2, 'H')` runs every two hours. `NUM_CYCLES` controls the
number of intervals. Failed tasks still retry hourly.

From this directory, install and start the workflow:

```sh
cylc validate .
cylc install .
cylc play auto-pull
```

Keep the Cylc scheduler running for automatic pulls. Use `cylc stop auto-pull`
to stop it and `cylc play auto-pull` to restart it. Inspect task failures and
logs with Cylc. After editing the workflow, run `cylc reinstall auto-pull`
and reload or restart it as appropriate.
