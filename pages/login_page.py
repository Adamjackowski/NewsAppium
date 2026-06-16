from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from pages.constants import DEFAULT_WAIT
from pages.locators import LoginPageLocators


class LoginPage(BasePage):
    """The app's login screen."""

    def is_opened(self) -> bool:
        """True when the username, password and login button are all visible."""
        try:
            for locator in (
                LoginPageLocators.LOGIN_INPUT,
                LoginPageLocators.PASSWORD_INPUT,
                LoginPageLocators.LOGIN_BUTTON,
            ):
                WebDriverWait(self.driver, DEFAULT_WAIT).until(
                    EC.visibility_of_element_located(locator)
                )
        except TimeoutException:
            return False
        return True

    def login_with(self, login: str, password: str) -> None:
        """Fill both credential fields and submit."""
        self.proceed_with_login(login)
        self.proceed_with_password(password)
        self.submit()

    def proceed_with_login(self, login: str) -> None:
        self.type(self.element(LoginPageLocators.LOGIN_INPUT), login)

    def proceed_with_password(self, password: str) -> None:
        self.type(self.element(LoginPageLocators.PASSWORD_INPUT), password)

    def submit(self) -> None:
        self.click(self.element(LoginPageLocators.LOGIN_BUTTON))

    def is_error_marker_displayed(self, marker_type: str) -> bool:
        """True when the validation toast for ``marker_type`` ("login"/"password") is shown."""
        if marker_type == "login":
            marker_locator = LoginPageLocators.WRONG_LOGIN_POPUP
            field_to_reclick = LoginPageLocators.LOGIN_INPUT
        else:
            marker_locator = LoginPageLocators.WRONG_PASSWORD_POPUP
            field_to_reclick = LoginPageLocators.PASSWORD_INPUT
        self.click(self.element(field_to_reclick))
        try:
            WebDriverWait(self.driver, DEFAULT_WAIT).until(
                EC.visibility_of_element_located(marker_locator)
            )
        except TimeoutException:
            return False
        return self.is_element_displayed(marker_locator)
