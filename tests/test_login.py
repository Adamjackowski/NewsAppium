import pytest

from pages.login_page import LoginPage
from pages.news_page import NewsPage
from pages.objects.user import User


@pytest.mark.e2e
def test_login_page_opened(driver):
    """The login screen is shown on a fresh launch."""
    login_page = LoginPage(driver)
    assert login_page.is_opened()


@pytest.mark.login_failed
@pytest.mark.parametrize(
    ("user_fixture", "present_marker", "absent_marker"),
    [
        ("wrong_login_user", "login", "password"),
        ("wrong_password_user", "password", "login"),
    ],
)
def test_login_fail(driver, request, user_fixture, present_marker, absent_marker):
    """Bad credentials surface the matching validation marker and keep the user on login."""
    user: User = request.getfixturevalue(user_fixture)
    login_page = LoginPage(driver)
    assert login_page.is_opened()

    login_page.login_with(user.login, user.password)

    assert login_page.is_error_marker_displayed(present_marker)
    assert not login_page.is_error_marker_displayed(absent_marker)
    # The user remains on the login screen after a failed attempt.
    assert login_page.is_opened()


@pytest.mark.e2e
def test_login_passed(driver, valid_user):
    """Valid credentials open the news feed."""
    login_page = LoginPage(driver)
    news_page = NewsPage(driver)
    assert login_page.is_opened()

    login_page.login_with(valid_user.login, valid_user.password)

    assert news_page.is_opened()


@pytest.mark.e2e
def test_reopen_app(driver, valid_user):
    """The session survives the app being closed and reopened."""
    login_page = LoginPage(driver)
    news_page = NewsPage(driver)
    assert login_page.is_opened()

    login_page.login_with(valid_user.login, valid_user.password)
    assert news_page.is_opened()

    news_page.close_app()
    news_page.open_app()
    assert news_page.is_opened()
