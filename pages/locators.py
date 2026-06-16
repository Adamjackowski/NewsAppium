from appium.webdriver.common.appiumby import AppiumBy


class NewsPageLocators:
    # ``AppiumBy.ID`` matches the Android resource-id for UiAutomator2.
    IMAGES = (AppiumBy.ID, "recyclerViewNews")
    IMAGE = (AppiumBy.ID, "imageView")
    ERROR_MESSAGE = (AppiumBy.ID, "textViewError")


class LoginPageLocators:
    LOGO = (AppiumBy.ID, "textViewLogo")
    LOGIN_BUTTON = (AppiumBy.ID, "buttonLogin")
    LOGIN_INPUT = (AppiumBy.ID, "editTextUserName")
    PASSWORD_INPUT = (AppiumBy.ID, "editTextPassword")
    # Validation toasts carry no resource-id, so they are matched on their
    # (stable) text content rather than a brittle layout XPath.
    WRONG_LOGIN_POPUP = (AppiumBy.XPATH, "//*[@text='Wrong user name']")
    WRONG_PASSWORD_POPUP = (AppiumBy.XPATH, "//*[@text='Wrong password']")
