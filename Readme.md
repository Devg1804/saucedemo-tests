# Saucedemo test automation

[![tests](https://github.com/Devg1804/saucedemo-tests/actions/workflows/tests.yaml/badge.svg)](https://github.com/Devg1804/saucedemo-tests/actions/workflows/tests.yaml)

An automated test framework for the [Swag Labs demo shop](https://www.saucedemo.com) and a public booking API.
It covers four layers of quality, runs in three browsers, runs identically on my laptop, in Docker and in CI, and produces an Allure report.

**Stack:** Python 3.14, pytest, Playwright, requests, axe-core, Pillow, Allure, Docker, GitHub Actions, ruff, mypy.

## What is tested

| Layer | What | Where | Marker |
| ----- | ---- | ----- | ------ |
| UI | Login (valid and invalid users), inventory, sorting, cart, checkout | `tests/test_*.py` | `smoke`, `regression` |
| API | Auth, create, read, update, delete bookings, negative cases | `tests/api/` | `api` |
| Accessibility | axe-core scan of login and products pages | `tests/test_accessibility.py` | `a11y` |
| Visual | Screenshot comparison with baselines made in Docker | `tests/test_visual.py` | `visual` |

UI tests target saucedemo. API tests target [restful-booker](https://restful-booker.herokuapp.com), a public practice API, because saucedemo has no API.

## Quick start

Requires Python 3.14.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows. On macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
playwright install
cp .env.example .env            # Windows: copy .env.example .env
pytest
```

## Run a subset

```bash
pytest -m smoke                 # fast checks
pytest -m api                   # API only, no browser
pytest -m a11y                  # accessibility
pytest --browser firefox        # another browser
pytest -n auto                  # in parallel
pytest --headed                 # watch the browser
```

## Run in Docker

No Python or browsers needed, only Docker.

```bash
docker compose build
docker compose run --rm tests                 # everything
docker compose run --rm tests pytest -m api   # one marker
```

Visual tests must be run (and their baselines updated) in Docker only, because screenshots differ between operating systems:

```bash
docker compose run --rm -e UPDATE_SNAPSHOTS=1 tests pytest -m visual -n 0
```

## Reports

- `reports/report.html`: simple self-contained HTML report.
- Allure: `pytest --alluredir=allure-results` then `allure serve allure-results`.
- Failed UI tests keep a trace and a screenshot in `test-results/`. Open a trace with `playwright show-trace <file>`.

## CI

GitHub Actions runs on every push, pull request, every night, and on demand:

| Job | What it does |
| --- | ------------ |
| `lint` | ruff (lint and format) and mypy |
| `api` | API tests, no browser |
| `ui` | UI and accessibility tests in Chromium, Firefox and WebKit |
| `docker` | Builds the image and runs the suite inside it, including visual tests |

Traces, screenshots and reports are uploaded as artifacts on every run.

## Project structure

```
tests/
  api/                  API tests, client and fixtures
  conftest.py           shared fixtures (cookie login, failure screenshots)
  test_login.py ...     UI tests
  test_accessibility.py axe checks
  test_visual.py        screenshot comparisons
  visual_helper.py      image comparison helper
  snapshots/            approved baseline images (made in Docker)
Dockerfile, docker-compose.yml
.github/workflows/tests.yaml
```

## Design decisions

- **Cookie login in a fixture.** Only the login tests use the login form. Every other test starts logged in through a cookie, which is faster and keeps one broken feature from failing every test.
- **API data is created and deleted by the tests themselves.** A factory fixture cleans up, so tests are independent and do not pollute the shared server.
- **API quirks are asserted as they are.** The booking API returns 200 for a failed login and 500 for an invalid body; the tests document that behaviour instead of pretending it is correct.
- **Accessibility rule.** The demo shop has known moderate violations. Tests fail on any critical or serious violation, and on any new violation outside a documented list.
- **Visual baselines are made in Docker only.** Rendering differs between operating systems, so the baseline and the comparison run in the same image. Visual tests are Chromium only.
- **Secrets stay out of git and out of the Docker image.** Credentials come from `.env` locally and from GitHub secrets in CI.

## Known limitations

- The target sites are public demo apps; their data and behaviour can change.
- The API server is shared and can be slow; tests have timeouts and clean up after themselves.
- Automated accessibility checks cover only part of what a manual review would.
