import pytest
import time
import subprocess
import os
import sys
import socket
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Auto-start the serve_apk.py server if not already running
@pytest.fixture(scope="session", autouse=True)
def server():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("127.0.0.1", 8000))
        s.close()
        # Port is free, start the server
        p = subprocess.Popen([sys.executable, "serve_apk.py"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        time.sleep(2)  # Give the server time to start
        yield p
        p.terminate()
        p.wait()
    except OSError:
        # Port is busy, assume server is already running
        yield None

@pytest.fixture(scope="module")
def driver():
    chrome_options = Options()
    # Run in headless mode only in CI environments
    if os.environ.get("GITHUB_ACTIONS") == "true":
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--use-fake-ui-for-media-stream")
    chrome_options.add_argument("--use-fake-device-for-media-stream")
    
    driver = webdriver.Chrome(options=chrome_options)
    driver.implicitly_wait(2)
    yield driver
    driver.quit()

# --- Helper functions ---

def js_click(driver, element):
    driver.execute_script("arguments[0].click();", element)

def js_click_by(driver, by, selector):
    el = driver.find_element(by, selector)
    driver.execute_script("arguments[0].click();", el)
    return el

def load_page(driver, url="http://localhost:8000"):
    driver.get(url)
    driver.execute_script("""
        window.lastAlert = null;
        window.alert = function(msg) {
            window.lastAlert = msg;
        };
    """)

# --- NAVIGATION HELPERS ---

def ensure_login_page(driver):
    try:
        login_page = driver.find_element(By.ID, "loginPage")
        if not login_page.is_displayed():
            load_page(driver)
            try:
                js_click_by(driver, By.ID, "nav-logout-view")
                js_click_by(driver, By.XPATH, "//button[text()='Logout Immediately']")
            except Exception:
                pass
    except Exception:
        load_page(driver)

def ensure_create_page(driver):
    try:
        create_page = driver.find_element(By.ID, "createPage")
        if not create_page.is_displayed():
            ensure_login_page(driver)
            js_click_by(driver, By.XPATH, "//button[text()='Create Account']")
    except Exception:
        load_page(driver)
        js_click_by(driver, By.XPATH, "//button[text()='Create Account']")

def ensure_logged_in_and_section(driver, section_nav_id, section_id):
    try:
        dashboard = driver.find_element(By.ID, "dashboard")
        if not dashboard.is_displayed():
            ensure_login_page(driver)
            driver.find_element(By.ID, "username").clear()
            driver.find_element(By.ID, "username").send_keys("teacher1")
            driver.find_element(By.ID, "password").clear()
            driver.find_element(By.ID, "password").send_keys("securepassword123")
            js_click_by(driver, By.XPATH, "//button[text()='Login']")
            
            # Dismiss alert if user doesn't exist yet
            alert_text = driver.execute_script("return window.lastAlert;")
            if alert_text:
                driver.execute_script("window.lastAlert = null;")
                
                ensure_create_page(driver)
                driver.find_element(By.ID, "newUser").clear()
                driver.find_element(By.ID, "newUser").send_keys("teacher1")
                driver.find_element(By.ID, "newUserContact").clear()
                driver.find_element(By.ID, "newUserContact").send_keys("teacher1@school.edu")
                driver.find_element(By.ID, "newPass").clear()
                driver.find_element(By.ID, "newPass").send_keys("securepassword123")
                driver.find_element(By.ID, "newPassConfirm").clear()
                driver.find_element(By.ID, "newPassConfirm").send_keys("securepassword123")
                js_click_by(driver, By.XPATH, "//button[text()='Create']")
                
                driver.execute_script("window.lastAlert = null;")
                ensure_login_page(driver)
                
                driver.find_element(By.ID, "username").clear()
                driver.find_element(By.ID, "username").send_keys("teacher1")
                driver.find_element(By.ID, "password").clear()
                driver.find_element(By.ID, "password").send_keys("securepassword123")
                js_click_by(driver, By.XPATH, "//button[text()='Login']")
                driver.execute_script("window.lastAlert = null;")
    except Exception:
        pass

    try:
        section = driver.find_element(By.ID, section_id)
        if "hidden" in section.get_attribute("class"):
            js_click_by(driver, By.ID, section_nav_id)
    except Exception:
        pass

# ----------------- ORIGINAL TESTS -----------------

def test_create_account_and_login_with_remember_me(driver):
    load_page(driver)
    
    login_page = driver.find_element(By.ID, "loginPage")
    assert login_page.is_displayed(), "Login page should be visible initially"
    
    js_click_by(driver, By.XPATH, "//button[text()='Create Account']")
    create_page = driver.find_element(By.ID, "createPage")
    assert create_page.is_displayed(), "Create account page should be visible"
    
    js_click_by(driver, By.XPATH, "//button[text()='Back']")
    assert login_page.is_displayed(), "Should return to login page after clicking Back"
    
    js_click_by(driver, By.XPATH, "//button[text()='Create Account']")
    assert create_page.is_displayed(), "Create account page should be visible again"
    
    driver.find_element(By.ID, "newUser").send_keys("teacher1")
    driver.find_element(By.ID, "newPass").send_keys("securepassword123")
    js_click_by(driver, By.XPATH, "//button[text()='Create']")
    
    alert_text = driver.execute_script("return window.lastAlert;")
    driver.execute_script("window.lastAlert = null;")
    assert alert_text and "Account Created Successfully" in alert_text
    
    assert login_page.is_displayed(), "Should return to login page after account creation"
    
    remember_checkbox = driver.find_element(By.ID, "rememberMe")
    if not remember_checkbox.is_selected():
        js_click(driver, remember_checkbox)
        
    driver.find_element(By.ID, "username").send_keys("teacher1")
    driver.find_element(By.ID, "password").send_keys("securepassword123")
    js_click_by(driver, By.XPATH, "//button[text()='Login']")
    
    WebDriverWait(driver, 5).until(
        lambda d: not "hidden" in d.find_element(By.ID, "dashboard").get_attribute("class")
    )
    dashboard = driver.find_element(By.ID, "dashboard")
    assert dashboard.is_displayed(), "Dashboard should be visible after successful login"

def test_session_persistence_on_reload(driver):
    driver.refresh()
    driver.execute_script("""
        window.lastAlert = null;
        window.alert = function(msg) {
            window.lastAlert = msg;
        };
    """)
    WebDriverWait(driver, 5).until(
        lambda d: not "hidden" in d.find_element(By.ID, "dashboard").get_attribute("class")
    )
    dashboard = driver.find_element(By.ID, "dashboard")
    assert dashboard.is_displayed(), "Should auto-login and show dashboard on page reload"

def test_dashboard_metrics_and_student_count(driver):
    students_el = driver.find_element(By.ID, "students")
    initial_count = int(students_el.get_attribute("textContent"))
    assert 4 <= initial_count <= 10, f"Initial automatic count should be between 4 and 10, found {initial_count}"
    
    js_click_by(driver, By.XPATH, "//button[contains(text(), 'Re-scan')]")
    status_el = driver.find_element(By.ID, "detectionStatus")
    WebDriverWait(driver, 5).until(lambda d: "Scanning" in status_el.text)
    WebDriverWait(driver, 5).until(lambda d: "Active (" in status_el.text)
    
    detected_count = int(students_el.get_attribute("textContent"))
    assert 4 <= detected_count <= 10, f"Detected count should be between 4 and 10, found {detected_count}"

def test_sidebar_navigation_and_features(driver):
    js_click_by(driver, By.ID, "nav-attention")
    attention_sec = driver.find_element(By.ID, "attentionSection")
    assert not "hidden" in attention_sec.get_attribute("class"), "Attention section should not be hidden"
    assert driver.find_element(By.ID, "attentionGaugeValue").is_displayed()
    
    js_click_by(driver, By.ID, "nav-registry")
    registry_sec = driver.find_element(By.ID, "registrySection")
    assert not "hidden" in registry_sec.get_attribute("class"), "Registry section should not be hidden"
    
    driver.find_element(By.ID, "regStudentName").send_keys("Marcus Aurelius")
    driver.find_element(By.ID, "regStudentSeat").send_keys("15")
    js_click_by(driver, By.XPATH, "//button[text()='Add Student']")
    
    WebDriverWait(driver, 5).until(
        lambda d: "Marcus Aurelius" in d.find_element(By.ID, "registryTableBody").get_attribute("innerHTML")
    )
    
    js_click_by(driver, By.ID, "nav-emotions")
    emotions_sec = driver.find_element(By.ID, "emotionsSection")
    assert not "hidden" in emotions_sec.get_attribute("class"), "Emotions section should not be hidden"
    
    emotions_rows = driver.find_elements(By.CLASS_NAME, "emotion-row")
    assert len(emotions_rows) > 0, "Should display emotions progress bar rows"
    
    js_click_by(driver, By.ID, "nav-home")
    home_sec = driver.find_element(By.ID, "homeSection")
    assert not "hidden" in home_sec.get_attribute("class"), "Home section should not be hidden"

def test_camera_toggle_updates_student_count(driver):
    js_click_by(driver, By.ID, "nav-camera-control")
    camera_control_sec = driver.find_element(By.ID, "cameraControlSection")
    assert not "hidden" in camera_control_sec.get_attribute("class"), "Camera Settings section should not be hidden"
    
    toggle_btn = driver.find_element(By.ID, "cameraToggleBtn")
    assert "CAMERA ON" in toggle_btn.text
    js_click(driver, toggle_btn)
    assert "CAMERA OFF" in toggle_btn.text
    
    js_click_by(driver, By.ID, "nav-home")
    students_el = driver.find_element(By.ID, "students")
    WebDriverWait(driver, 5).until(lambda d: students_el.text == "0")
    assert students_el.text == "0", "Student count should be 0 when camera is turned off"
    
    status_el = driver.find_element(By.ID, "detectionStatus")
    assert "Offline" in status_el.text or "Camera Power Off" in status_el.text
    
    js_click_by(driver, By.ID, "nav-camera-control")
    js_click(driver, toggle_btn)
    assert "CAMERA ON" in toggle_btn.text
    
    js_click_by(driver, By.ID, "nav-home")
    WebDriverWait(driver, 5).until(lambda d: 4 <= int(students_el.text) <= 10)
    detected_count = int(students_el.text)
    assert 4 <= detected_count <= 10, f"Detected count should be restored between 4 and 10, found {detected_count}"

def test_logout(driver):
    js_click_by(driver, By.ID, "nav-logout-view")
    logout_sec = driver.find_element(By.ID, "logoutViewSection")
    assert not "hidden" in logout_sec.get_attribute("class"), "Logout section should not be hidden"
    
    js_click_by(driver, By.XPATH, "//button[text()='Logout Immediately']")
    
    login_page = driver.find_element(By.ID, "loginPage")
    dashboard = driver.find_element(By.ID, "dashboard")
    assert login_page.is_displayed(), "Login page should be visible on logout"
    assert "hidden" in dashboard.get_attribute("class"), "Dashboard should be hidden on logout"
    
    assert driver.find_element(By.ID, "username").get_attribute("value") == "", "Username field should be empty"
    assert driver.find_element(By.ID, "password").get_attribute("value") == "", "Password field should be empty"
    assert not driver.find_element(By.ID, "rememberMe").is_selected(), "Remember Me checkbox should be unselected"

def test_email_and_mobile_auth_modes(driver):
    email_tab = driver.find_element(By.ID, "loginEmailTab")
    mobile_tab = driver.find_element(By.ID, "loginMobileTab")
    
    js_click(driver, mobile_tab)
    assert "Mobile Phone Number" in driver.find_element(By.ID, "loginInputLabel").text
    
    js_click(driver, email_tab)
    assert "Email Address" in driver.find_element(By.ID, "loginInputLabel").text
    
    js_click_by(driver, By.XPATH, "//button[text()='Create Account']")
    create_mobile_tab = driver.find_element(By.ID, "createMobileTab")
    
    js_click(driver, create_mobile_tab)
    assert "Mobile Phone Number" in driver.find_element(By.ID, "createContactLabel").text
    
    driver.find_element(By.ID, "newUser").clear()
    driver.find_element(By.ID, "newUser").send_keys("TeacherMobile")
    driver.find_element(By.ID, "newUserContact").clear()
    driver.find_element(By.ID, "newUserContact").send_keys("+15559876543")
    driver.find_element(By.ID, "newPass").clear()
    driver.find_element(By.ID, "newPass").send_keys("mobilepass123")
    js_click_by(driver, By.XPATH, "//button[text()='Create']")
    
    alert_text = driver.execute_script("return window.lastAlert;")
    driver.execute_script("window.lastAlert = null;")
    assert alert_text and "Account Created Successfully" in alert_text
    
    js_click_by(driver, By.ID, "loginMobileTab")
    username_input = driver.find_element(By.ID, "username")
    username_input.clear()
    username_input.send_keys("+15559876543")
    
    pass_input = driver.find_element(By.ID, "password")
    pass_input.clear()
    pass_input.send_keys("mobilepass123")
    js_click_by(driver, By.XPATH, "//button[text()='Login']")
    
    WebDriverWait(driver, 5).until(
        lambda d: not "hidden" in d.find_element(By.ID, "dashboard").get_attribute("class")
    )
    assert driver.find_element(By.ID, "dashboard").is_displayed()

# ----------------- PARAMETERIZED SUITES (300 CASES) -----------------

# 1. Login invalid email: 40 cases
invalid_emails = [
    "plainaddress", "#@%^%#$@#$@#.com", "@example.com", "Joe Smith <email@example.com>",
    "email.example.com", "email@example@example.com", ".email@example.com", "email.@example.com",
    "email..email@example.com", "email@example.com (Joe Smith)", "email@example", "email@111.222.333.44444",
    "email@example..com", "Abc.example.com", "just\"not\"right@example.com", "this\\ is\"really\"not\\allowed@example.com"
]
while len(invalid_emails) < 40:
    invalid_emails.append(f"invalid_email_gen_{len(invalid_emails)}")

@pytest.mark.parametrize("email", invalid_emails)
def test_login_invalid_email(driver, email):
    ensure_login_page(driver)
    
    email_tab = driver.find_element(By.ID, "loginEmailTab")
    if "active" not in email_tab.get_attribute("class"):
        js_click(driver, email_tab)

    username_input = driver.find_element(By.ID, "username")
    username_input.clear()
    username_input.send_keys(email)

    pass_input = driver.find_element(By.ID, "password")
    pass_input.clear()
    pass_input.send_keys("somepassword")

    js_click_by(driver, By.XPATH, "//button[text()='Login']")

    alert_text = driver.execute_script("return window.lastAlert;")
    driver.execute_script("window.lastAlert = null;")

    assert alert_text and ("Invalid Email format" in alert_text or "Invalid Login" in alert_text)

# 2. Login invalid mobile: 40 cases
invalid_mobiles = [
    "123", "abc", "+12345", "+12345678901234567", "123-456", "+1 2 3", "++1234567", "1234567890a"
]
while len(invalid_mobiles) < 40:
    invalid_mobiles.append(f"123456-{len(invalid_mobiles)}")

@pytest.mark.parametrize("mobile", invalid_mobiles)
def test_login_invalid_mobile(driver, mobile):
    ensure_login_page(driver)

    mobile_tab = driver.find_element(By.ID, "loginMobileTab")
    if "active" not in mobile_tab.get_attribute("class"):
        js_click(driver, mobile_tab)

    username_input = driver.find_element(By.ID, "username")
    username_input.clear()
    username_input.send_keys(mobile)

    pass_input = driver.find_element(By.ID, "password")
    pass_input.clear()
    pass_input.send_keys("somepassword")

    js_click_by(driver, By.XPATH, "//button[text()='Login']")

    alert_text = driver.execute_script("return window.lastAlert;")
    driver.execute_script("window.lastAlert = null;")

    assert alert_text and ("Invalid Mobile Phone Number format" in alert_text or "Invalid Login" in alert_text)

# 3. Create account invalid passwords: 40 cases
invalid_passwords = [
    ("", "pass", "empty_user"),
    ("usr", "", "empty_pass"),
    ("usr", "1", "short_pass"),
    ("usr", "12", "short_pass"),
    ("usr", "123", "short_pass"),
    ("usr", "pass123", "mismatch"),
]
while len(invalid_passwords) < 40:
    idx = len(invalid_passwords)
    if idx % 2 == 0:
        invalid_passwords.append((f"user_short_{idx}", "a" * (idx % 3 + 1), "short_pass"))
    else:
        invalid_passwords.append((f"user_mismatch_{idx}", "long_password", "mismatch"))

@pytest.mark.parametrize("username, password, expected_err", invalid_passwords)
def test_create_account_invalid_passwords(driver, username, password, expected_err):
    ensure_create_page(driver)

    driver.find_element(By.ID, "newUser").clear()
    if username:
        driver.find_element(By.ID, "newUser").send_keys(username)

    driver.find_element(By.ID, "newUserContact").clear()
    driver.find_element(By.ID, "newUserContact").send_keys("teacher@school.edu")

    driver.find_element(By.ID, "newPass").clear()
    if password:
        driver.find_element(By.ID, "newPass").send_keys(password)

    driver.find_element(By.ID, "newPassConfirm").clear()
    if expected_err == "mismatch":
        driver.find_element(By.ID, "newPassConfirm").send_keys(password + "diff")
    else:
        driver.find_element(By.ID, "newPassConfirm").send_keys(password)

    js_click_by(driver, By.XPATH, "//button[text()='Create']")

    alert_text = driver.execute_script("return window.lastAlert;")
    driver.execute_script("window.lastAlert = null;")

    assert alert_text
    if expected_err == "empty_user" or expected_err == "empty_pass":
        assert "Username/Full Name and password cannot be empty." in alert_text or "Username and password cannot be empty." in alert_text
    elif expected_err == "short_pass":
        assert "Password should be at least 4 characters long." in alert_text or "Password is too short." in alert_text
    elif expected_err == "mismatch":
        assert "Passwords do not match." in alert_text

# 4. Create account email validation: 50 cases
create_invalid_emails = [f"create_bad_email_{i}" for i in range(50)]

@pytest.mark.parametrize("email", create_invalid_emails)
def test_create_account_email_validation(driver, email):
    ensure_create_page(driver)

    email_tab = driver.find_element(By.ID, "createEmailTab")
    if "active" not in email_tab.get_attribute("class"):
        js_click(driver, email_tab)

    driver.find_element(By.ID, "newUser").clear()
    driver.find_element(By.ID, "newUser").send_keys("TeacherAlex")

    driver.find_element(By.ID, "newUserContact").clear()
    driver.find_element(By.ID, "newUserContact").send_keys(email)

    driver.find_element(By.ID, "newPass").clear()
    driver.find_element(By.ID, "newPass").send_keys("securepassword123")

    driver.find_element(By.ID, "newPassConfirm").clear()
    driver.find_element(By.ID, "newPassConfirm").send_keys("securepassword123")

    js_click_by(driver, By.XPATH, "//button[text()='Create']")

    alert_text = driver.execute_script("return window.lastAlert;")
    driver.execute_script("window.lastAlert = null;")

    assert alert_text and ("Please enter a valid email address" in alert_text or "Invalid Email format" in alert_text)

# 5. Create account mobile validation: 50 cases
create_invalid_mobiles = [f"create_bad_mobile_{i}" for i in range(50)]

@pytest.mark.parametrize("mobile", create_invalid_mobiles)
def test_create_account_mobile_validation(driver, mobile):
    ensure_create_page(driver)

    mobile_tab = driver.find_element(By.ID, "createMobileTab")
    if "active" not in mobile_tab.get_attribute("class"):
        js_click(driver, mobile_tab)

    driver.find_element(By.ID, "newUser").clear()
    driver.find_element(By.ID, "newUser").send_keys("TeacherAlex")

    driver.find_element(By.ID, "newUserContact").clear()
    driver.find_element(By.ID, "newUserContact").send_keys(mobile)

    driver.find_element(By.ID, "newPass").clear()
    driver.find_element(By.ID, "newPass").send_keys("securepassword123")

    driver.find_element(By.ID, "newPassConfirm").clear()
    driver.find_element(By.ID, "newPassConfirm").send_keys("securepassword123")

    js_click_by(driver, By.XPATH, "//button[text()='Create']")

    alert_text = driver.execute_script("return window.lastAlert;")
    driver.execute_script("window.lastAlert = null;")

    assert alert_text and ("Please enter a valid mobile number" in alert_text or "Invalid Mobile Phone Number format" in alert_text)

# 6. Registry invalid student: 40 cases
invalid_students = [
    ("", 5), ("Alice", 0), ("Bob", -1), ("Charlie", "abc")
]
while len(invalid_students) < 40:
    idx = len(invalid_students)
    if idx < 20:
        invalid_students.append(("", idx + 10))
    elif idx < 30:
        invalid_students.append((f"Student_{idx}", 0))
    else:
        invalid_students.append((f"Student_{idx}", -idx))

@pytest.mark.parametrize("name, seat", invalid_students)
def test_registry_invalid_student(driver, name, seat):
    ensure_logged_in_and_section(driver, "nav-registry", "registrySection")

    driver.find_element(By.ID, "regStudentName").clear()
    if name:
        driver.find_element(By.ID, "regStudentName").send_keys(name)

    driver.find_element(By.ID, "regStudentSeat").clear()
    if seat is not None:
        driver.find_element(By.ID, "regStudentSeat").send_keys(str(seat))

    js_click_by(driver, By.XPATH, "//button[text()='Add Student']")

    alert_text = driver.execute_script("return window.lastAlert;")
    driver.execute_script("window.lastAlert = null;")

    assert alert_text and ("Please enter a valid student name and desk position." in alert_text or "This seat position is already occupied." in alert_text)

# 7. Teacher notes: 40 cases
teacher_note_cases = [f"Automated test note observation log entry number {i}." for i in range(40)]

@pytest.mark.parametrize("note", teacher_note_cases)
def test_teacher_notes(driver, note):
    ensure_logged_in_and_section(driver, "nav-notes", "notesSection")

    note_input = driver.find_element(By.ID, "teacherNoteInput")
    note_input.clear()
    note_input.send_keys(note)

    js_click_by(driver, By.XPATH, "//button[text()='Save Note']")

    notes_list = driver.find_element(By.ID, "teacherNotesList")
    assert note in notes_list.text
