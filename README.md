# auto-pull

A Cylc 8 workflow that pulls updates into `~/rose-meta-github/um_meta` and
`~/rose-meta-github/jules` on the hour (UTC). Pulls are fast-forward only and
will fail rather than merge divergent history. Git authentication must work
without interactive prompts, and each checkout must have a configured upstream.
Each task waits for its previous cycle to succeed. A shared queue allows up to
one more concurrent task than the number of repositories.
The task logs show a message before each pull and Git's verbose output,
including fetch details even when the checkout is already up to date.

The `EXPT_CALENDAR` and `EXPT_BASIS` template variables default to
`gregorian` and `now`. Set them with Cylc's `--set` option if a different
calendar or initial cycle point is needed. The workflow requires a
date-time calendar for its wall-clock trigger. The first cycle is at or
after the initial cycle point.

Set `RESUB` in `flow.cylc` to change the cycle interval, or override it with
`--set`. It is a positive integer and unit:
`D` for days, `H` for hours, `M` for minutes, or `S` for seconds. It defaults
to `(1, 'M')`; for example, `(2, 'H')` runs every two hours. `RUN_LENGTH`
sets the final cycle point relative to the initial point as an ISO 8601
duration, defaulting to `PT100M` (100 minutes); it can be overridden with
`--set`. `RETRY_DELAY` sets the delay between
failed-task retries as an ISO 8601 duration; it defaults to `PT1M` (one minute)
and can also be overridden with `--set`. `NUM_RETRIES` controls the number of
retries, defaults to 10, and can likewise be overridden with `--set`.

The housekeeping task runs after every pull task in its cycle has finished,
whether it succeeded or failed. It removes older `log/job/<cycle point>`
directories, retaining the three newest and any with active tasks. Scheduler
and other workflow logs are not removed. Housekeeping requires `sqlite3` on
localhost to identify active cycles.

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
