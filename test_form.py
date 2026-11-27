import os
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()

    # Если тест запускается в CI (GitHub Actions, GitLab и т.д.), включаем headless-режим
    if os.getenv("CI") or os.getenv("GITHUB_ACTIONS"):
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")

    # Фиксируем размер окна для стабильности тестов
    options.add_argument("--window-size=1920,1080")

    # Инициализируем драйвер (Selenium 4.6+ сам скачает нужный ChromeDriver)
    browser = webdriver.Chrome(options=options)

    # Даём браузеру 10 секунд на глобальные ожидания (страховка)
    browser.implicitly_wait(5)

    yield browser

    # Гарантированно закрываем браузер после завершения теста, даже если он упал
    browser.quit()


def test_successful_login(driver):
    # 1. Открываем страницу
    driver.get("https://the-internet.herokuapp.com/login")

    # 2. Находим элементы с помощью явных ожиданий (Best Practice)
    username_input = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "username"))
    )
    password_input = driver.find_element(By.ID, "password")
    login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")

    # 3. Вводим данные и нажимаем кнопку
    username_input.send_keys("tomsmith")
    password_input.send_keys("SuperSecretPassword!")
    login_button.click()

    # 4. Проверяем успешный вход
    success_message = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".flash.success"))
    )

    assert "You logged into a secure area!" in success_message.text
    assert "/secure" in driver.current_url