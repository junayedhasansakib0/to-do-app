// API base — /api prefix used in backend routes
const API_BASE = "/api";

// Helper: Show alert messages
function showMessage(message, type = "error") {
  alert(`${type.toUpperCase()}: ${message}`);
}

// Helper: Get JWT token from localStorage
function getToken() {
  return localStorage.getItem("token");
}

// Helper: Redirect to another page
function redirectTo(page) {
  window.location.href = page;
}

// Common logic: Auto day/night mode + current time update
document.addEventListener("DOMContentLoaded", () => {
  // Auto switch to night mode based on local time (6 PM to 6 AM)
  const hour = new Date().getHours();
  if (hour >= 18 || hour < 6) {
    document.body.classList.add("night");
  }

  // Update current time every second
  function updateTime() {
    const now = new Date().toLocaleTimeString();
    document.querySelectorAll("#current-time").forEach((el) => {
      if (el) el.textContent = now;
    });
  }
  updateTime();
  setInterval(updateTime, 1000);

  // Determine current page and run appropriate handler
  const path = window.location.pathname.split("/").pop() || "index.html";

  if (path === "signup.html") {
    handleSignup();
  } else if (path === "verify.html") {
    handleVerify();
  } else if (path === "login.html") {
    handleLogin();
  } else if (path === "dashboard.html") {
    handleDashboard();
  }
  // index.html has no special logic
});

// Signup form handler
function handleSignup() {
  const form = document.getElementById("signup-form");
  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const name = document.getElementById("name").value.trim();
    const age = document.getElementById("age").value;
    const dob = document.getElementById("dob").value;
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    try {
      const res = await fetch(`${API_BASE}/signup`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, age, dob, email, password }),
      });

      const data = await res.json();

      if (res.ok) {
        showMessage(data.message, "success");
        redirectTo("verify.html");
      } else {
        showMessage(data.error || "Signup failed");
      }
    } catch (err) {
      showMessage("Network error. Check if server is running.");
    }
  });
}

// Verify form handler
function handleVerify() {
  const form = document.getElementById("verify-form");
  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const email = document.getElementById("email").value.trim();
    const code = document.getElementById("code").value.trim();

    try {
      const res = await fetch(`${API_BASE}/verify`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, code }),
      });

      const data = await res.json();

      if (res.ok) {
        showMessage(data.message, "success");
        redirectTo("login.html");
      } else {
        showMessage(data.error || "Verification failed");
      }
    } catch (err) {
      showMessage("Network error");
    }
  });
}

// Login form handler
function handleLogin() {
  const form = document.getElementById("login-form");
  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    try {
      const res = await fetch(`${API_BASE}/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });

      const data = await res.json();

      if (res.ok) {
        localStorage.setItem("token", data.token);
        redirectTo("dashboard.html");
      } else {
        showMessage(data.error || "Login failed");
      }
    } catch (err) {
      showMessage("Network error");
    }
  });
}

// Dashboard handler — load tasks, add, complete, delete, logout
function handleDashboard() {
  const token = getToken();
  if (!token) {
    redirectTo("login.html");
    return;
  }

  const taskList = document.getElementById("task-list");
  const addForm = document.getElementById("add-task-form");
  const logoutBtn = document.getElementById("logout");

  // Load all tasks for the logged-in user
  async function loadTasks() {
    try {
      const res = await fetch(`${API_BASE}/tasks`, {
        headers: { Authorization: token },
      });

      const data = await res.json();

      if (res.ok) {
        taskList.innerHTML = "";
        data.tasks.forEach((task) => {
          const li = document.createElement("li");
          // Add priority class for styling and completed class
          li.className = `priority-${task.priority} ${
            task.completed ? "completed" : ""
          }`;
          li.innerHTML = `
                        <span>${task.description} — ${
            task.priority
          } Priority — ${task.type}</span>
                        <div>
                            ${
                              !task.completed
                                ? `<button class="complete-btn" data-id="${task.id}">Complete</button>`
                                : ""
                            }
                            <button class="delete-btn" data-id="${
                              task.id
                            }">Delete</button>
                        </div>
                    `;
          taskList.appendChild(li);
        });
      } else {
        showMessage(data.error || "Failed to load tasks");
        if (res.status === 401) {
          localStorage.removeItem("token");
          redirectTo("login.html");
        }
      }
    } catch (err) {
      showMessage("Network error while loading tasks");
    }
  }

  loadTasks();

  // Add new task
  if (addForm) {
    addForm.addEventListener("submit", async (e) => {
      e.preventDefault();

      const description = document.getElementById("description").value.trim();
      const priority = document.getElementById("priority").value;
      const type = document.getElementById("type").value;

      if (!description) return;

      try {
        const res = await fetch(`${API_BASE}/tasks`, {
          method: "POST",
          headers: { "Content-Type": "application/json", Authorization: token },
          body: JSON.stringify({ description, priority, type }),
        });

        const data = await res.json();

        if (res.ok) {
          addForm.reset();
          loadTasks();
        } else {
          showMessage(data.error || "Failed to add task");
        }
      } catch (err) {
        showMessage("Network error");
      }
    });
  }

  // Event delegation for complete and delete buttons
  taskList.addEventListener("click", async (e) => {
    if (e.target.classList.contains("complete-btn")) {
      const id = e.target.dataset.id;
      try {
        const res = await fetch(`${API_BASE}/tasks/${id}`, {
          method: "PUT",
          headers: { Authorization: token },
        });
        if (res.ok) loadTasks();
      } catch (err) {
        showMessage("Network error");
      }
    } else if (e.target.classList.contains("delete-btn")) {
      const id = e.target.dataset.id;
      try {
        const res = await fetch(`${API_BASE}/tasks/${id}`, {
          method: "DELETE",
          headers: { Authorization: token },
        });
        if (res.ok) loadTasks();
      } catch (err) {
        showMessage("Network error");
      }
    }
  });

  // Logout
  if (logoutBtn) {
    logoutBtn.addEventListener("click", () => {
      localStorage.removeItem("token");
      redirectTo("index.html");
    });
  }
}
