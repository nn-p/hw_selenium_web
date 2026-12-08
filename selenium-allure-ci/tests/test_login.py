import os
import pytest
import allure
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@pytest.fixture(scope="function")
def driver():
    options = webdriver.ChromeOptions()

    # Если тест запускается в CI (GitHub Actions), включаем headless-режим
    if os.getenv("CI") or os.getenv("GITHUB_ACTIONS"):
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")

    # Фиксируем размер окна для стабильности тестов
    options.add_argument("--window-size=1920,1080")

    # Инициализируем драйвер (Selenium 4.6+ сам скачает нужный ChromeDriver)
    browser = webdriver.Chrome(options=options)

    # Даём браузеру 5 секунд на глобальные ожидания (страховка)
    browser.implicitly_wait(5)

    yield browser

    # Гарантированно закрываем браузер после завершения теста
    browser.quit()


@allure.epic("UI Тестирование")
@allure.feature("Авторизация")
@allure.story("Успешный вход в систему")
@allure.title("Успешная авторизация с валидными данными")
@allure.description("Проверяет, что пользователь с корректными учетными данными "
                    "(tomsmith / SuperSecretPassword!) может войти в защищенную область.")
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("ui", "smoke", "login")
def test_successful_login(driver):
    with allure.step("Открываем страницу логина"):
        driver.get("https://the-internet.herokuapp.com/login")

    with allure.step("Находим поля ввода и кнопку логина"):
        username_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "username"))
        )
        password_input = driver.find_element(By.ID, "password")
        login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")

    with allure.step("Вводим учетные данные и нажимаем кнопку входа"):
        username_input.send_keys("tomsmith")
        password_input.send_keys("SuperSecretPassword!")
        login_button.click()

    with allure.step("Проверяем появление сообщения об успешном входе"):
        success_message = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".flash.success"))
        )
        assert "You logged into a secure area!" in success_message.text

    with allure.step("Проверяем изменение URL на /secure"):
        assert "/secure" in driver.current_url

    with allure.step("Делаем и прикрепляем скриншот успешной страницы в отчёт"):
        allure.attach(
            driver.get_screenshot_as_png(),
            name="Экран после успешного входа",
            attachment_type=allure.attachment_type.PNG
        )