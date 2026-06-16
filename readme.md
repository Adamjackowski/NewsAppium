News App — Appium UI Tests
==========================

End-to-end UI tests for the **News** Android app, written with
[Appium](https://appium.io/) (UiAutomator2 driver) driven by **pytest**, and
structured as a Page Object Model (POM).

## Requirements

- Python 3.10+
- [Appium 2.x](https://appium.io/docs/en/latest/quickstart/) with the
  **UiAutomator2** driver installed (`appium driver install uiautomator2`).
- An Android device or emulator (developer mode + USB debugging enabled).
- The app binary `app-debug.apk` placed in the repo root (see below).

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"        # runtime + dev deps (pinned in pyproject.toml)
# or: pip install -r requirements.txt
```

### The `app-debug.apk` binary

The 5 MB `app-debug.apk` is **not** committed to git (it is a build artifact).
Obtain it from the News app's build output / release page and place it in the
repository root. The driver fixture loads it from `./app-debug.apk`.

## Credentials

Credentials are resolved by the root `conftest.py`, in order:

1. Environment variables `NEWS_EXISTING_LOGIN`, `NEWS_EXISTING_PASSWORD`,
   `NEWS_NOT_EXISTING_LOGIN`, `NEWS_NOT_EXISTING_PASSWORD` (used in CI).
2. `data/config.json` (local; **gitignored** — copy `data/config.example.json`
   and fill it in).

```bash
cp data/config.example.json data/config.json   # then edit
```

## Device configuration

Device/server details default to sensible values but are overridable via env
vars so the suite isn't pinned to one machine:

| Variable                | Default                   |
| ----------------------- | ------------------------- |
| `NEWS_APPIUM_SERVER`    | `http://localhost:4723`   |
| `NEWS_DEVICE_NAME`      | `R58N35ZGQ7E`             |
| `NEWS_PLATFORM_NAME`    | `Android`                 |
| `NEWS_PLATFORM_VERSION` | `11`                      |

## Running the tests

The live UI suite needs a running Appium server **and** a connected
device/emulator, so it is **local-only** (it cannot run on hosted CI):

```bash
# 1. start Appium in another terminal:  appium
# 2. connect a device/emulator, then:
pytest                       # full suite
pytest -m login_failed       # negative login scenarios only
pytest -m e2e                # happy-path scenarios only
pytest tests/test_login.py::test_login_fail   # a single test
```

On failure a screenshot of the last screen is saved under `screenshots/`.

## Static checks (run in CI)

```bash
ruff check . && ruff format --check .
mypy pages tests conftest.py
pytest --collect-only        # validates imports & locators without a device
```

CI (`.github/workflows/tests.yml`) runs **lint + type check only**; the device
tests are local-only as noted above.

## Project layout

- `pages/base_page.py` — `BasePage(driver)`: typed Appium element helpers.
- `pages/{login,news}_page.py` — one class per screen; methods return
  values/booleans (assertions live in the tests, never in page objects).
- `pages/locators.py` — `AppiumBy` locators (resource-id where available).
- `pages/constants.py` — app package/activity and explicit-wait timeouts.
- `pages/objects/user.py` — `User` dataclass; credentials come from fixtures.
- `conftest.py` — `credentials` + `User` factory fixtures, the function-scoped
  `driver` fixture, and screenshot-on-failure.
