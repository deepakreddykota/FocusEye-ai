import time
import socket
import subprocess
import sys
import os
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

TARGET_URL = "http://localhost:8000"

def start_server_if_needed():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("127.0.0.1", 8000))
        s.close()
        # Port 8000 is free, start serve_apk.py
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        server_script = os.path.join(base_dir, "serve_apk.py")
        print(f"Starting server via: python {server_script}")
        p = subprocess.Popen([sys.executable, server_script], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        time.sleep(2)  # Give the server time to boot
        return p
    except OSError:
        print("Server is already running on port 8000.")
        return None

def run_e2e_tests():
    server_process = start_server_if_needed()
    
    # Configure Selenium Driver
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--use-fake-ui-for-media-stream")
    chrome_options.add_argument("--use-fake-device-for-media-stream")
    chrome_options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Chrome(options=chrome_options)
    driver.implicitly_wait(1)
    
    test_results = []
    
    try:
        # Load application
        print(f"Loading frontend at {TARGET_URL}...")
        driver.get(TARGET_URL)
        
        # Inject alert mocker
        driver.execute_script("""
            window.lastAlert = null;
            window.alert = function(msg) {
                window.lastAlert = msg;
            };
        """)
        
        # Pre-create test user 'teacher1' so we can log in for authenticated tests
        try:
            create_btn = driver.find_element(By.XPATH, "//button[text()='Create Account']")
            driver.execute_script("arguments[0].click();", create_btn)
            driver.find_element(By.ID, "newUser").send_keys("teacher1")
            driver.find_element(By.ID, "newPass").send_keys("securepassword123")
            
            submit_btn = driver.find_element(By.XPATH, "//button[text()='Create']")
            driver.execute_script("arguments[0].click();", submit_btn)
            
            driver.execute_script("window.lastAlert = null;")
        except Exception:
            pass # Account might already exist
            
        # Helper navigation functions
        def reset_to_login():
            try:
                driver.execute_script("localStorage.clear(); sessionStorage.clear();")
                driver.get(TARGET_URL)
                driver.execute_script("""
                    window.lastAlert = null;
                    window.alert = function(msg) {
                        window.lastAlert = msg;
                    };
                """)
            except Exception as e:
                print(f"Warning inside reset_to_login: {e}")
            
        def ensure_logged_in():
            try:
                dashboard = driver.find_element(By.ID, "dashboard")
                if not "hidden" in dashboard.get_attribute("class"):
                    return # already logged in
            except Exception:
                pass
                
            reset_to_login()
            driver.find_element(By.ID, "username").send_keys("teacher1")
            driver.find_element(By.ID, "password").send_keys("securepassword123")
            
            login_btn = driver.find_element(By.XPATH, "//button[text()='Login']")
            driver.execute_script("arguments[0].click();", login_btn)
            
            driver.execute_script("window.lastAlert = null;")
            
            WebDriverWait(driver, 5).until(
                lambda d: not "hidden" in d.find_element(By.ID, "dashboard").get_attribute("class")
            )
            
        # 1. Email Login Validation Tests (50 cases)
        print("Running Email Login Validation Tests (50 cases)...")
        for i in range(50):
            case_id = f"TC-LOG-EM-{i+1:03d}"
            case_name = f"Login with invalid email format - Case {i+1}"
            username = f"invalid_email_{i}@test"
            password = f"password_{i}"
            
            start_time = time.perf_counter()
            status = "FAIL"
            err_msg = ""
            
            try:
                reset_to_login()
                
                # Switch to Email Tab
                email_tab = driver.find_element(By.ID, "loginEmailTab")
                if "active" not in email_tab.get_attribute("class"):
                    email_tab.click()
                    
                driver.find_element(By.ID, "username").send_keys(username)
                driver.find_element(By.ID, "password").send_keys(password)
                driver.find_element(By.XPATH, "//button[text()='Login']").click()
                
                alert_text = driver.execute_script("return window.lastAlert;")
                driver.execute_script("window.lastAlert = null;")
                
                if alert_text and ("Invalid Email format" in alert_text or "Invalid Login" in alert_text or "Please enter" in alert_text):
                    status = "PASS"
                else:
                    err_msg = f"Unexpected alert text: {alert_text}"
            except Exception as e:
                err_msg = str(e)
                
            duration = (time.perf_counter() - start_time) * 1000
            test_results.append({
                "ID": case_id, "Name": case_name, "Category": "Email Login Validation",
                "Status": status, "Duration (ms)": duration, "Error": err_msg
            })
            
        # 2. Mobile Login Validation Tests (40 cases)
        print("Running Mobile Login Validation Tests (40 cases)...")
        for i in range(40):
            case_id = f"TC-LOG-MB-{i+1:03d}"
            case_name = f"Login with invalid mobile format - Case {i+1}"
            username = "1" * (i % 5 + 1)
            password = f"password_{i}"
            
            start_time = time.perf_counter()
            status = "FAIL"
            err_msg = ""
            
            try:
                reset_to_login()
                
                # Switch to Mobile Tab
                mobile_tab = driver.find_element(By.ID, "loginMobileTab")
                if "active" not in mobile_tab.get_attribute("class"):
                    mobile_tab.click()
                    
                driver.find_element(By.ID, "username").send_keys(username)
                driver.find_element(By.ID, "password").send_keys(password)
                driver.find_element(By.XPATH, "//button[text()='Login']").click()
                
                alert_text = driver.execute_script("return window.lastAlert;")
                driver.execute_script("window.lastAlert = null;")
                
                if alert_text and ("Invalid Mobile Phone Number format" in alert_text or "Invalid Login" in alert_text or "Please enter" in alert_text):
                    status = "PASS"
                else:
                    err_msg = f"Unexpected alert text: {alert_text}"
            except Exception as e:
                err_msg = str(e)
                
            duration = (time.perf_counter() - start_time) * 1000
            test_results.append({
                "ID": case_id, "Name": case_name, "Category": "Mobile Login Validation",
                "Status": status, "Duration (ms)": duration, "Error": err_msg
            })
            
        # 3. Create Account Password Validation Tests (40 cases)
        print("Running Create Account Password Validation Tests (40 cases)...")
        for i in range(40):
            case_id = f"TC-CRE-PW-{i+1:03d}"
            case_name = f"Create account with invalid password criteria - Case {i+1}"
            
            username = f"user_{i}"
            contact = 'teacher@school.edu'
            if i % 2 == 0:
                password = 'a' * (i % 3 + 1)
                confirm = password
                expected_err = "Password"
            else:
                password = 'long_password'
                confirm = 'long_password_diff'
                expected_err = "Passwords do not match"
                
            start_time = time.perf_counter()
            status = "FAIL"
            err_msg = ""
            
            try:
                reset_to_login()
                driver.find_element(By.XPATH, "//button[text()='Create Account']").click()
                
                driver.find_element(By.ID, "newUser").send_keys(username)
                driver.find_element(By.ID, "newUserContact").send_keys(contact)
                driver.find_element(By.ID, "newPass").send_keys(password)
                driver.find_element(By.ID, "newPassConfirm").send_keys(confirm)
                driver.find_element(By.XPATH, "//button[text()='Create']").click()
                
                alert_text = driver.execute_script("return window.lastAlert;")
                driver.execute_script("window.lastAlert = null;")
                
                if alert_text and (expected_err in alert_text or "Passwords do not match" in alert_text or "too short" in alert_text):
                    status = "PASS"
                else:
                    err_msg = f"Unexpected alert text: {alert_text}"
            except Exception as e:
                err_msg = str(e)
                
            duration = (time.perf_counter() - start_time) * 1000
            test_results.append({
                "ID": case_id, "Name": case_name, "Category": "Password Criteria Validation",
                "Status": status, "Duration (ms)": duration, "Error": err_msg
            })
            
        # 4. Create Account Email Validation Tests (50 cases)
        print("Running Create Account Email Validation Tests (50 cases)...")
        for i in range(50):
            case_id = f"TC-CRE-EM-{i+1:03d}"
            case_name = f"Create account with invalid email formatting - Case {i+1}"
            contact = f"create_bad_email_{i}"
            
            start_time = time.perf_counter()
            status = "FAIL"
            err_msg = ""
            
            try:
                reset_to_login()
                driver.find_element(By.XPATH, "//button[text()='Create Account']").click()
                
                email_tab = driver.find_element(By.ID, "createEmailTab")
                if "active" not in email_tab.get_attribute("class"):
                    email_tab.click()
                    
                driver.find_element(By.ID, "newUser").send_keys("TeacherAlex")
                driver.find_element(By.ID, "newUserContact").send_keys(contact)
                driver.find_element(By.ID, "newPass").send_keys("securepassword123")
                driver.find_element(By.ID, "newPassConfirm").send_keys("securepassword123")
                driver.find_element(By.XPATH, "//button[text()='Create']").click()
                
                alert_text = driver.execute_script("return window.lastAlert;")
                driver.execute_script("window.lastAlert = null;")
                
                if alert_text and ("Please enter a valid email address" in alert_text or "Invalid Email format" in alert_text):
                    status = "PASS"
                else:
                    err_msg = f"Unexpected alert text: {alert_text}"
            except Exception as e:
                err_msg = str(e)
                
            duration = (time.perf_counter() - start_time) * 1000
            test_results.append({
                "ID": case_id, "Name": case_name, "Category": "Create Email Validation",
                "Status": status, "Duration (ms)": duration, "Error": err_msg
            })
            
        # 5. Create Account Mobile Validation Tests (50 cases)
        print("Running Create Account Mobile Validation Tests (50 cases)...")
        for i in range(50):
            case_id = f"TC-CRE-MB-{i+1:03d}"
            case_name = f"Create account with invalid mobile formatting - Case {i+1}"
            contact = f"create_bad_mobile_{i}"
            
            start_time = time.perf_counter()
            status = "FAIL"
            err_msg = ""
            
            try:
                reset_to_login()
                driver.find_element(By.XPATH, "//button[text()='Create Account']").click()
                
                mobile_tab = driver.find_element(By.ID, "createMobileTab")
                if "active" not in mobile_tab.get_attribute("class"):
                    mobile_tab.click()
                    
                driver.find_element(By.ID, "newUser").send_keys("TeacherAlex")
                driver.find_element(By.ID, "newUserContact").send_keys(contact)
                driver.find_element(By.ID, "newPass").send_keys("securepassword123")
                driver.find_element(By.ID, "newPassConfirm").send_keys("securepassword123")
                driver.find_element(By.XPATH, "//button[text()='Create']").click()
                
                alert_text = driver.execute_script("return window.lastAlert;")
                driver.execute_script("window.lastAlert = null;")
                
                if alert_text and ("Please enter a valid mobile number" in alert_text or "Invalid Mobile Phone Number format" in alert_text):
                    status = "PASS"
                else:
                    err_msg = f"Unexpected alert text: {alert_text}"
            except Exception as e:
                err_msg = str(e)
                
            duration = (time.perf_counter() - start_time) * 1000
            test_results.append({
                "ID": case_id, "Name": case_name, "Category": "Create Mobile Validation",
                "Status": status, "Duration (ms)": duration, "Error": err_msg
            })
            
        # 6. Student Registry Validation Tests (40 cases)
        print("Running Student Registry Validation Tests (40 cases)...")
        ensure_logged_in()
        registry_btn = driver.find_element(By.ID, "nav-registry")
        driver.execute_script("arguments[0].click();", registry_btn)
        
        for i in range(40):
            case_id = f"TC-REG-ST-{i+1:03d}"
            case_name = f"Add student with invalid seat or empty name - Case {i+1}"
            
            name = "" if i < 20 else f"Student_{i}"
            seat = i + 10 if i < 20 else (0 if i < 30 else -i)
            
            start_time = time.perf_counter()
            status = "FAIL"
            err_msg = ""
            
            try:
                name_field = driver.find_element(By.ID, "regStudentName")
                seat_field = driver.find_element(By.ID, "regStudentSeat")
                
                name_field.clear()
                name_field.send_keys(name)
                seat_field.clear()
                seat_field.send_keys(str(seat))
                
                driver.find_element(By.XPATH, "//button[text()='Add Student']").click()
                
                alert_text = driver.execute_script("return window.lastAlert;")
                driver.execute_script("window.lastAlert = null;")
                
                if alert_text and ("Please enter a valid student name and desk position." in alert_text or "occupied" in alert_text):
                    status = "PASS"
                else:
                    err_msg = f"Unexpected alert text: {alert_text}"
            except Exception as e:
                err_msg = str(e)
                
            duration = (time.perf_counter() - start_time) * 1000
            test_results.append({
                "ID": case_id, "Name": case_name, "Category": "Student Registry Validation",
                "Status": status, "Duration (ms)": duration, "Error": err_msg
            })
            
        # 7. Teacher Observations & Notes Tests (40 cases)
        print("Running Teacher Observations & Notes Tests (40 cases)...")
        ensure_logged_in()
        notes_btn = driver.find_element(By.ID, "nav-notes")
        driver.execute_script("arguments[0].click();", notes_btn)
        
        for i in range(40):
            case_id = f"TC-NTS-TC-{i+1:03d}"
            case_name = f"Add and verify teacher log entry - Case {i+1}"
            note_text = f"Automated test note observation log entry number {i}."
            
            start_time = time.perf_counter()
            status = "FAIL"
            err_msg = ""
            
            try:
                note_input = driver.find_element(By.ID, "teacherNoteInput")
                note_input.clear()
                note_input.send_keys(note_text)
                
                driver.find_element(By.XPATH, "//button[text()='Save Note']").click()
                
                # Verify note is listed
                notes_list = driver.find_element(By.ID, "teacherNotesList")
                if note_text in notes_list.text:
                    status = "PASS"
                else:
                    err_msg = "Note not found in saved list"
            except Exception as e:
                err_msg = str(e)
                
            duration = (time.perf_counter() - start_time) * 1000
            test_results.append({
                "ID": case_id, "Name": case_name, "Category": "Teacher Notes Functionality",
                "Status": status, "Duration (ms)": duration, "Error": err_msg
            })
            
    finally:
        try:
            driver.quit()
        except Exception:
            pass
        if server_process:
            print("Terminating testing server...")
            server_process.terminate()
            server_process.wait()
            
    # Export Results to Excel
    generate_excel_report(test_results)

def generate_excel_report(results):
    wb = openpyxl.Workbook()
    
    # 1. Summary Sheet
    ws_summary = wb.active
    ws_summary.title = "Test Summary"
    ws_summary.views.sheetView[0].showGridLines = True
    
    # Title
    ws_summary["A1"] = "FocusEye E2E Test Execution Summary"
    ws_summary["A1"].font = Font(name="Segoe UI", size=16, bold=True, color="2E7D32")
    ws_summary.row_dimensions[1].height = 30
    
    # Summary Calculations
    total_tests = len(results)
    passed_tests = sum(1 for r in results if r["Status"] == "PASS")
    failed_tests = total_tests - passed_tests
    pass_rate = (passed_tests / total_tests) * 100 if total_tests > 0 else 0
    total_duration = sum(r["Duration (ms)"] for r in results)
    
    headers = ["Metric", "Value", "Description"]
    ws_summary.append([]) # spacer
    ws_summary.append(headers)
    
    summary_data = [
        ("Total Test Cases Run", total_tests, "Total validation cases executed"),
        ("Passed Tests", passed_tests, "Successful test assertions"),
        ("Failed Tests", failed_tests, "Unsuccessful test assertions"),
        ("Pass Rate (%)", f"{pass_rate:.2f}%", "Percentage of tests passed"),
        ("Total Execution Time", f"{total_duration/1000:.2f} s", "Total E2E script execution time")
    ]
    
    for row in summary_data:
        ws_summary.append(row)
        
    # Styling Summary Table
    header_fill = PatternFill(start_color="2E7D32", end_color="2E7D32", fill_type="solid")
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    text_font = Font(name="Segoe UI", size=11)
    
    ws_summary.row_dimensions[3].height = 24
    for col_idx in range(1, 4):
        cell = ws_summary.cell(row=3, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")
        
    for r_idx in range(4, 9):
        ws_summary.row_dimensions[r_idx].height = 20
        for col_idx in range(1, 4):
            cell = ws_summary.cell(row=r_idx, column=col_idx)
            cell.font = text_font
            if col_idx == 1:
                cell.font = Font(name="Segoe UI", size=11, bold=True)
                
    # 2. Details Sheet
    ws_details = wb.create_sheet(title="Execution Details")
    ws_details.views.sheetView[0].showGridLines = True
    
    details_headers = ["Test Case ID", "Test Case Name", "Category", "Status", "Duration (ms)", "Error Message"]
    ws_details.append(details_headers)
    ws_details.row_dimensions[1].height = 24
    
    for col_idx in range(1, 7):
        cell = ws_details.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")
        
    pass_fill = PatternFill(start_color="E8F5E9", end_color="E8F5E9", fill_type="solid")
    fail_fill = PatternFill(start_color="FFEBEE", end_color="FFEBEE", fill_type="solid")
    
    for r_idx, r in enumerate(results, start=2):
        ws_details.append([
            r["ID"],
            r["Name"],
            r["Category"],
            r["Status"],
            round(r["Duration (ms)"], 2),
            r["Error"]
        ])
        ws_details.row_dimensions[r_idx].height = 20
        status_cell = ws_details.cell(row=r_idx, column=4)
        if r["Status"] == "PASS":
            status_cell.fill = pass_fill
            status_cell.font = Font(name="Segoe UI", size=11, color="2E7D32", bold=True)
        else:
            status_cell.fill = fail_fill
            status_cell.font = Font(name="Segoe UI", size=11, color="C62828", bold=True)
            
    # Auto-adjust column widths
    for ws in [ws_summary, ws_details]:
        for col in ws.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = get_column_letter(col[0].column)
            ws.column_dimensions[col_letter].width = max(max_len + 3, 12)
            
    base_dir = os.path.dirname(os.path.abspath(__file__))
    timestamp = time.strftime("%Y-%m-%dT%H-%M-%S")
    filename = os.path.join(base_dir, f"E2E_Test_Report_FocusEye_{timestamp}.xlsx")
    wb.save(filename)
    print(f"E2E test results saved successfully to: {filename}")

if __name__ == "__main__":
    run_e2e_tests()
