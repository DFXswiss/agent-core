# Contributing

- Branch from `develop`. Never push to `develop` or `main`.
- Open a draft pull request. For a pull request into `develop` the A38 guard sets Ready (see below). A human merges.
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
request comment or a push stays under ten minutes, waiting included: make a slow job faster instead of raising its
`timeout-minutes`.

- `test.yml` (check `pytest`): every pull request and every push to `develop` and `main`, 8 minutes. A new commit of a
  pull request cancels the run of the older one; every push has a concurrency group of its own, so it neither waits
  nor is cancelled.
- `a38-guard.yml`: 4 minutes for a pull request, a comment or a finished `test` run, so a run that waits behind the
  run of the same head still ends within 8 minutes. The scheduled sweep of all open pull requests may take 45
  minutes; it is no pull request or push run.
- `agent-core-dev.yaml`, `agent-core-prd.yaml`: build and publish the image on a push to `develop` or `main` (or by
  `workflow_dispatch`), 8 minutes, no queue.
- `auto-release-pr.yaml`: queues behind its own previous run, 4 minutes each, so wait and run end within 8 minutes.
- `platform-hub.yml`, `platform-web.yml`: started by hand only (`workflow_dispatch`), 30 minutes each
  (docs/platform/spec/07-testing.md section 8).

Pull requests from forks get no secret: the checks of a pull request read none, their token is read-only, and nothing
is built for deployment or published from a pull request. Every action from outside this repository is pinned to a
full commit SHA.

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
