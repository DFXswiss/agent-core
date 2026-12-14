# Contributing

- Branch from `develop`. Never push to `develop` or `main`.
- Open a draft pull request. For a pull request into `develop` the A38 guard sets Ready (see below). A human merges. Planned: once DFXswiss/agent#1132 is rolled out, agent.dfx.swiss merges a pull request of the classes in `.github/auto-merge.json` (Markdown-only or tests-only) automatically once every ADR-695 condition holds; everything else a human merges.
- A new test that holds the register of a rule's exceptions (an allowlist, an exemption list, CI or workflow pins) is added to the `except` list of the tests class in `.github/auto-merge.json` in the same pull request.
- Sign commits with the GitHub identity that owns the commits.
- Public repository: English for commits, pull requests, and comments.
- Do not name private repositories, internal hostnames, or internal infrastructure.
- Team membership changes belong in `teams.yaml` and go through a pull request.
- Add or update tests in the same change.
- Run `pytest` before you push.

## Local CI report (A38)

Pull requests into `develop` follow the A38 process defined in
[docs/a38.md](https://github.com/DFXswiss/agent/blob/3528240c62d72e8f50f8ec5ddda0c4d213f0f04a/docs/a38.md)
and the guard guide
[docs/a38-guard.md](https://github.com/DFXswiss/agent/blob/3528240c62d72e8f50f8ec5ddda0c4d213f0f04a/docs/a38-guard.md)
of DFXswiss/agent: the author posts a complete local CI report for the current
head and a review record as separate comments. The configuration is
[`.github/a38.json`](.github/a38.json) and
[`.github/pr-guard.json`](.github/pr-guard.json).

A pull request needs two reviews. One review is enough only when the opener is
listed in `one_review_authors` of the trusted `.github/pr-guard.json` on the
default branch. The guard workflow, not the author, sets Ready. Bootstrap of
this policy follows the approval path in the standard.

The release pull request from `develop` to `main` is outside this scope: `main`
is excluded in `.github/pr-guard.json`, and no local CI report is posted for it.
Measure the local report in a virtual environment with Python 3.12, the version
CI uses.

## Continuous integration

The workflows run on GitHub-hosted runners only, never on self-hosted ones. Every run of a pull request, a pull
request comment or a push stays under ten minutes, waiting and the workflows it starts included: make a slow job
faster instead of raising its `timeout-minutes`.

- `test.yml`: every pull request and every push to `develop` and `main`. The suite runs in four parallel shards
  (`pytest shard 1/4` to `4/4`), each with a PostgreSQL server of its own and 4 minutes;
  `.github/pytest_shards.py` puts every test file into exactly one shard, balanced by the measured durations in
  `.github/pytest-durations.json` (update them when a shard comes close to its limit). The job `pytest`, the required
  check, then passes only when every shard passed (1 minute). A new commit of a pull request cancels the run of the
  older one; every push has a concurrency group of its own, so it neither waits nor is cancelled. Locally, `pytest`
  runs the whole suite at once.
- `a38-guard.yml`: 2 minutes for a pull request, a comment, a finished `test` run or a dispatch for one pull request
  (the longest run before took 83 s). The scheduled sweep of all open pull requests may take 45 minutes; it is no
  pull request or push run.
- The longest chain: a push to a pull request (or to `develop` or `main`) starts the shards (4) and then `pytest` (1),
  whose completion starts the guard (`workflow_run`), which may wait behind the guard run of the same head started by
  `pull_request_target` (2) and then runs (2): 4 + 1 + 2 + 2 = 9 minutes. A comment run waits at most behind one
  comment run of the same pull request: 2 + 2 = 4.
- `agent-core-dev.yaml`, `agent-core-prd.yaml`: build and publish the image on a push to `develop` or `main` (or by
  `workflow_dispatch`), 8 minutes, no queue, and no workflow of this repository follows them. What they notify (the
  image publish endpoint after a push, or a `repository_dispatch` to the repository named by `DISPATCH_REPO` after a
  manual run) starts follow-up runs outside this repository, which these limits do not cover.
- `auto-release-pr.yaml`: queues behind its own previous run, 4 minutes each, so wait and run end within 8 minutes.
  The runs of the release pull request it opens with `GITHUB_TOKEN` are created and held for approval; its head is
  the tip of `develop`, whose push run of `test.yml` already reports the check `pytest` on that commit. Only checks
  that also report on a push may be required on `main`; `dfx pr guard` is not one of them (`main` is excluded in
  `.github/pr-guard.json`).

Pull requests from forks get no secret: the checks of a pull request read none, their token is read-only, and nothing
is built for deployment or published from a pull request. Every action from outside this repository is pinned to a
full commit SHA.

The one deliberate exception to "no write token in runs of fork pull requests" is the A38 guard (`a38-guard.yml`). It
runs on `pull_request_target` and `issue_comment` with the write scopes its guide requires (statuses, pull requests,
issues, contents, actions), so that it can set statuses, comment, mark Ready and approve held runs. It is a trusted
action pinned to a reviewed commit of DFXswiss/agent, and it checks out and runs no code of the pull request.

## Dashboard lists (newest first)

Every list on the website, and every array of rows in `GET /api/state`, is **newest first**. Newest means the latest change, not insertion order and not alphabetical id.

- Store tables (`session`, `task`, `pings`, and the other replica keys in `/api/state`): `row_replica.updated_at` descending, then `row_id` descending.
- Devices: `created_at` descending, then `id` descending.

The website renders `/api/state` in that order. A filter must keep relative order. Do not append a new row at the bottom.

There are three documented exceptions:

- `GET /api/session-timeline?id=<id>` is a log and is therefore oldest first, with ties ordered by row id and then table name; tool calls within a lane run keep producer order because they are the log of that run.
- The owned-agents list (`GET /auth/me` `owned_agents` and the dashboard **Agents** section) follows the roster in `teams.yaml`, sorted by login, because roster entries carry no change time. The pair page's login selector lists the signed-in login first, then the same owned-agents list.
- The signed-in user's team names (`GET /auth/me` `teams`) are sorted by name, because roster entries carry no change time.

## Pull request text

Four sentences of summary, then details if needed.
