"""Base page object: thin, typed wrappers over the Appium ``WebDriver``."""

from typing import Any

from appium.webdriver.webdriver import WebDriver
from appium.webdriver.webelement import WebElement
from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from pages.constants import APP_PACKAGE, DEFAULT_WAIT, INPUT_VALUE_WAIT

Locator = tuple[str, str]
# Appium's ``WebElement.get_attribute`` may return a string, a parsed dict, or None.
AttributeValue = str | dict[Any, Any] | None


class BasePage:
    """Common element interactions shared by every screen."""

    def __init__(self, driver: WebDriver) -> None:
        self.driver = driver

    def element(self, locator: Locator, timeout: int = DEFAULT_WAIT) -> WebElement:
        """Wait for a single element to be visible, then return it."""
        WebDriverWait(self.driver, timeout).until(EC.visibility_of_element_located(locator))
        return self.driver.find_element(*locator)

    def elements(self, locator: Locator) -> list[WebElement]:
        """Return all elements matching ``locator`` (possibly empty)."""
        return self.driver.find_elements(*locator)

    def type(self, element: WebElement, value: str) -> None:
        """Clear a text field and type ``value`` into it."""
        element.clear()
        element.send_keys(value)
        try:
            self.driver.hide_keyboard()
        except WebDriverException:
            # No soft keyboard was open — nothing to hide.
            pass

    def click(self, element: WebElement) -> None:
        """Click an element."""
        element.click()

    def get_input_value(
        self, element: WebElement, timeout: int = INPUT_VALUE_WAIT
    ) -> AttributeValue:
        """Return the field's ``value`` once it becomes non-empty (waits up to ``timeout``)."""
        try:
            WebDriverWait(self.driver, timeout).until(
                lambda _: element.get_attribute("value") not in (None, "")
            )
        except TimeoutException:
            pass
        return element.get_attribute("value")

    def get_input_empty_value(
        self, element: WebElement, timeout: int = INPUT_VALUE_WAIT
    ) -> AttributeValue:
        """Return the field's ``value`` once it becomes empty (waits up to ``timeout``)."""
        try:
            WebDriverWait(self.driver, timeout).until(
                lambda _: element.get_attribute("value") in (None, "")
            )
        except TimeoutException:
            pass
        return element.get_attribute("value")

    def check_input_value(
        self, element: WebElement, expected_value: str, text_hidden: bool = False
    ) -> bool:
        """True when an element's text matches ``expected_value``.

        For masked fields (``text_hidden``) only the length is comparable.
        """
        if text_hidden:
            return len(expected_value) == len(element.text)
        return expected_value == element.text

    def is_element_displayed(self, locator: Locator) -> bool:
        """True when an element exists and is displayed, else False."""
        try:
            return self.driver.find_element(*locator).is_displayed()
        except (NoSuchElementException, StaleElementReferenceException, WebDriverException):
            return False

    def close_app(self) -> None:
        """Terminate the app under test."""
        self.driver.terminate_app(APP_PACKAGE)

    def open_app(self) -> None:
        """(Re)launch the app under test."""
        self.driver.activate_app(APP_PACKAGE)
