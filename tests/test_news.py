import pytest

from pages.login_page import LoginPage
from pages.news_page import NewsPage


@pytest.mark.e2e
def test_images_are_displayed(driver, valid_user):
    """The feed renders at least one news item after login."""
    login_page = LoginPage(driver)
    news_page = NewsPage(driver)
    assert login_page.is_opened()

    login_page.login_with(valid_user.login, valid_user.password)
    assert news_page.is_opened()
    assert news_page.has_images()


@pytest.mark.e2e
def test_offline_mode(driver, valid_user):
    """With no connectivity, logging in surfaces the error view.

    Airplane mode is set on the device here; the ``driver`` fixture restores
    connectivity in teardown so the next test is not affected.
    """
    login_page = LoginPage(driver)
    news_page = NewsPage(driver)
    assert login_page.is_opened()

    # 0 = airplane mode (no wifi, no data).
    driver.set_network_connection(0)
    login_page.login_with(valid_user.login, valid_user.password)

    assert news_page.is_opened(error_message=True)


@pytest.mark.e2e
def test_redirection(driver, valid_user):
    """Tapping a news item opens it in the browser."""
    login_page = LoginPage(driver)
    news_page = NewsPage(driver)
    assert login_page.is_opened()

    login_page.login_with(valid_user.login, valid_user.password)
    assert news_page.is_opened()

    news_page.click_image()
    assert news_page.check_redirection()
