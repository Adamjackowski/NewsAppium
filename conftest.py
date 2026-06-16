"""Shared pytest fixtures for the News Appium (UiAutomator2) suite.

Credentials are resolved once per session from environment variables (used in
CI) or, failing that, ``data/config.json`` (used locally). The Appium driver is
created per test so each test starts from a clean app install, and device
details are configurable via ``NEWS_*`` environment variables.
"""

import json
import os
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.webdriver import WebDriver
from selenium.common.exceptions import WebDriverException

from pages.constants import APP_PACKAGE, LOGIN_ACTIVITY
from pages.objects.user import User

ROOT_DIR = Path(__file__).parent
CONFIG_PATH = ROOT_DIR / "data" / "config.json"
APK_PATH = ROOT_DIR / "app-debug.apk"
SCREENSHOTS_DIR = ROOT_DIR / "screenshots"

_CREDENTIAL_KEYS = (
    "existing_login",
    "existing_password",
    "not_existing_login",
    "not_existing_password",
)

# --- Appium / device configuration (override via env vars) ------------------
# Appium 2.x serves at the root path (no ``/wd/hub``).
APPIUM_SERVER = os.environ.get("NEWS_APPIUM_SERVER", "http://localhost:4723")
DEVICE_NAME = os.environ.get("NEWS_DEVICE_NAME", "R58N35ZGQ7E")
PLATFORM_NAME = os.environ.get("NEWS_PLATFORM_NAME", "Android")
PLATFORM_VERSION = os.environ.get("NEWS_PLATFORM_VERSION", "11")

# Appium network-connection bitmask: 6 = wifi + data on, 0 = airplane mode.
NETWORK_CONNECTION_ALL = 6


def _load_credentials() -> dict[str, str]:
    """Load credentials from ``NEWS_*`` env vars, else ``data/config.json``."""
    env = {key: os.environ.get(f"NEWS_{key.upper()}") for key in _CREDENTIAL_KEYS}
    if all(env.values()):
        return {key: value for key, value in env.items() if value is not None}
    if CONFIG_PATH.exists():
        with CONFIG_PATH.open(encoding="utf-8") as config_file:
            return json.load(config_file)
    raise RuntimeError(
        f"No credentials found. Set NEWS_* environment variables or create "
        f"{CONFIG_PATH} (copy data/config.example.json and fill it in)."
    )


@pytest.fixture(scope="session")
def credentials() -> dict[str, str]:
    """Resolved credential dictionary for the test session."""
    return _load_credentials()


@pytest.fixture
def valid_user(credentials: dict[str, str]) -> User:
    """A user with valid login credentials."""
    return User(credentials["existing_login"], credentials["existing_password"])


@pytest.fixture
def wrong_login_user(credentials: dict[str, str]) -> User:
    """A user whose login does not exist."""
    return User(credentials["not_existing_login"], credentials["not_existing_password"])


@pytest.fixture
def wrong_password_user(credentials: dict[str, str]) -> User:
    """A user with a valid login but an incorrect password."""
    return User(credentials["existing_login"], credentials["not_existing_password"])


def _build_options() -> UiAutomator2Options:
    options = UiAutomator2Options()
    options.platform_name = PLATFORM_NAME
    options.platform_version = PLATFORM_VERSION
    options.device_name = DEVICE_NAME
    options.app = str(APK_PATH)
    options.app_package = APP_PACKAGE
    options.app_activity = LOGIN_ACTIVITY
    # Reinstall the app for every test so each starts from a clean state.
    options.no_reset = False
    options.full_reset = True
    options.set_capability("clearSystemFiles", True)
    return options


@pytest.fixture
def driver(request: pytest.FixtureRequest) -> Iterator[WebDriver]:
    """A function-scoped Appium driver: fresh app install per test.

    On teardown, connectivity is restored (so a test that switches the device
    into airplane mode never leaks that state forward) and, if the test failed,
    a screenshot is saved under ``screenshots/``.
    """
    drv = webdriver.Remote(APPIUM_SERVER, options=_build_options())
    drv.set_network_connection(NETWORK_CONNECTION_ALL)
    try:
        yield drv
    finally:
        report = getattr(request.node, "rep_call", None)
        if report is not None and report.failed:
            SCREENSHOTS_DIR.mkdir(exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            drv.save_screenshot(str(SCREENSHOTS_DIR / f"{request.node.name}_{stamp}.png"))
        try:
            drv.set_network_connection(NETWORK_CONNECTION_ALL)
        except WebDriverException:
            pass
        drv.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """Stash each phase's report on the item so fixtures can see pass/fail."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)
