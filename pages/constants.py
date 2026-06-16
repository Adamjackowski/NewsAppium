"""Shared, app-specific constants for the News Appium suite."""

# Android application under test.
APP_PACKAGE = "com.test.news"
LOGIN_ACTIVITY = "com.test.news.features.login.presentation.LoginActivity"

# Package Android opens an article in (used to assert the redirect-to-browser flow).
CHROME_PACKAGE = "com.android.chrome"

# Explicit-wait timeouts (seconds).
DEFAULT_WAIT = 3
NEWS_LOAD_WAIT = 10
INPUT_VALUE_WAIT = 5
