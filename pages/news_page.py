from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from pages.constants import CHROME_PACKAGE, NEWS_LOAD_WAIT
from pages.locators import NewsPageLocators


class NewsPage(BasePage):
    """The post-login news feed."""

    def is_opened(self, error_message: bool = False) -> bool:
        """True when the feed (or, if ``error_message``, the error view) is visible."""
        locator = NewsPageLocators.ERROR_MESSAGE if error_message else NewsPageLocators.IMAGES
        try:
            WebDriverWait(self.driver, NEWS_LOAD_WAIT).until(
                EC.visibility_of_element_located(locator)
            )
        except TimeoutException:
            return False
        return self.is_element_displayed(locator)

    def check_redirection(self) -> bool:
        """True when the foreground app is the browser (an article was opened)."""
        return self.driver.current_package == CHROME_PACKAGE

    def click_image(self) -> None:
        """Tap the first news item in the feed."""
        WebDriverWait(self.driver, NEWS_LOAD_WAIT).until(
            lambda _: len(self.elements(NewsPageLocators.IMAGES)) >= 1
        )
        self.click(self.elements(NewsPageLocators.IMAGES)[0])

    def has_images(self) -> bool:
        """True when at least one news item has loaded."""
        try:
            WebDriverWait(self.driver, NEWS_LOAD_WAIT).until(
                lambda _: len(self.elements(NewsPageLocators.IMAGES)) >= 1
            )
        except TimeoutException:
            return False
        return True
