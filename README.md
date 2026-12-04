# auto-pull

A Cylc 8 workflow that pulls updates into `~/rose-meta-github/um_meta`
every minute. Pulls are fast-forward only and will fail
rather than merge divergent history. Git authentication must work without
interactive prompts, and the checkout must have a configured upstream.
Each cycle waits for the previous cycle to start; the queue limit also
prevents pulls from running concurrently.
The task logs show a message before each pull and Git's verbose output,
including fetch details even when the checkout is already up to date.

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
