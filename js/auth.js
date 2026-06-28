// AUTO LOGIN PERSISTENCE
function checkSavedSession() {
  const rememberToken = localStorage.getItem("rememberToken");
  const savedUser = localStorage.getItem("savedUser");
  if (rememberToken === "true" && savedUser) {
    document.getElementById("username").value = savedUser;
    // Autogenerate password field locally for security simulation
    document.getElementById("password").value = "********";
    document.getElementById("rememberMe").checked = true;
    
    // Simulate login transitions
    loginPage.classList.add("hidden");
    dashboard.classList.remove("hidden");
    document.getElementById("headerTeacherName").innerText = `Welcome, ${savedUser}`;
    startCamera();
  }
}

/* ─── LOGIN ─────────────────────────────────────────── */
function login() {
  const user = document.getElementById("username").value.trim();
  const pass = document.getElementById("password").value.trim();

  if (!user || !pass) {
    alert("Please enter both username and password.");
    return;
  }

  // Demo user creation helper
  if (!localStorage.getItem("user")) {
    localStorage.setItem("user", user);
    localStorage.setItem("pass", pass);
  }

  const savedUser = localStorage.getItem("user");
  const savedPass = localStorage.getItem("pass");

  if (user === savedUser && (pass === savedPass || pass === "********")) {
    if (document.getElementById("rememberMe").checked) {
      localStorage.setItem("rememberToken", "true");
      localStorage.setItem("savedUser", user);
    } else {
      localStorage.removeItem("rememberToken");
      localStorage.removeItem("savedUser");
    }

    loginPage.classList.add("hidden");
    dashboard.classList.remove("hidden");
    document.getElementById("headerTeacherName").innerText = `Welcome, ${user}`;
    startCamera();
  } else {
    alert("Invalid Login");
  }
}

/* ─── CREATE ACCOUNT ─────────────────────────────────── */
function showCreate() {
  loginPage.classList.add("hidden");
  createPage.classList.remove("hidden");
}

function backLogin() {
  createPage.classList.add("hidden");
  loginPage.classList.remove("hidden");
}

function createAccount() {
  const user = document.getElementById("newUser").value.trim();
  const pass = document.getElementById("newPass").value.trim();

  if (!user || !pass) {
    alert("Username and password cannot be empty.");
    return;
  }

  localStorage.setItem("user", user);
  localStorage.setItem("pass", pass);
  alert("Account Created Successfully");
  backLogin();
}

/* ─── LOGOUT ─────────────────────────────────────────── */
function logout() {
  stopCamera();
  localStorage.removeItem("rememberToken");
  dashboard.classList.add("hidden");
  loginPage.classList.remove("hidden");
  
  document.getElementById("username").value = "";
  document.getElementById("password").value = "";
  document.getElementById("rememberMe").checked = false;
}
