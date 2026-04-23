const API_BASE = "http://localhost:8000/api";

async function removeOldLocalLabCache() {
  if ("serviceWorker" in navigator) {
    const registrations = await navigator.serviceWorker.getRegistrations();
    for (const registration of registrations) {
      await registration.unregister();
    }
  }

  if ("caches" in window) {
    const keys = await caches.keys();
    for (const key of keys) {
      await caches.delete(key);
    }
  }
}

const loginView = document.querySelector("#login-view");
const dashboardView = document.querySelector("#dashboard-view");
const loginForm = document.querySelector("#login-form");
const commentForm = document.querySelector("#comment-form");
const loginError = document.querySelector("#login-error");
const dashboardError = document.querySelector("#dashboard-error");
const profile = document.querySelector("#profile");
const commentsList = document.querySelector("#comments-list");
const logoutButton = document.querySelector("#logout-button");

function getToken() {
  return localStorage.getItem("demo_zap_token");
}

function setToken(token) {
  localStorage.setItem("demo_zap_token", token);
}

function clearToken() {
  localStorage.removeItem("demo_zap_token");
}

function showDashboard() {
  loginView.classList.add("hidden");
  dashboardView.classList.remove("hidden");
}

function showLogin() {
  dashboardView.classList.add("hidden");
  loginView.classList.remove("hidden");
}

async function apiFetch(path, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };

  const token = getToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || `HTTP ${response.status}`);
  }

  return response.json();
}

async function loadDashboard() {
  dashboardError.textContent = "";
  const me = await apiFetch("/profile");
  profile.textContent = `${me.full_name} (@${me.username})`;

  const comments = await apiFetch("/comments");
  commentsList.innerHTML = "";

  for (const comment of comments) {
    const item = document.createElement("li");
    const text = document.createElement("div");
    const date = document.createElement("time");

    text.textContent = comment.content;
    date.dateTime = comment.created_at;
    date.textContent = new Date(comment.created_at).toLocaleString();

    item.append(text, date);
    commentsList.appendChild(item);
  }
}

loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  loginError.textContent = "";

  const username = document.querySelector("#username").value;
  const password = document.querySelector("#password").value;

  try {
    const data = await apiFetch("/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    });
    setToken(data.access_token);
    showDashboard();
    await loadDashboard();
  } catch (error) {
    loginError.textContent = error.message;
  }
});

commentForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  dashboardError.textContent = "";

  const input = document.querySelector("#comment-content");

  try {
    await apiFetch("/comments", {
      method: "POST",
      body: JSON.stringify({ content: input.value }),
    });
    input.value = "";
    await loadDashboard();
  } catch (error) {
    dashboardError.textContent = error.message;
  }
});

logoutButton.addEventListener("click", () => {
  clearToken();
  showLogin();
});

if (getToken()) {
  showDashboard();
  loadDashboard().catch(() => {
    clearToken();
    showLogin();
  });
}

removeOldLocalLabCache().catch(() => {
  // Si el navegador no permite limpiar caches, la app sigue funcionando.
});
