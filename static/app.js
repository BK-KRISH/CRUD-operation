const API_URL = window.location.protocol === "file:" ? "http://127.0.0.1:8000" : "";

const AVATAR_COLORS = ["#4f46e5", "#0d9488", "#ea580c", "#e11d48", "#7c3aed", "#0284c7", "#16a34a"];
const PILL_STYLES = [
  { bg: "#eef2ff", text: "#4338ca" },
  { bg: "#ccfbf1", text: "#0f766e" },
  { bg: "#fef3c7", text: "#b45309" },
  { bg: "#ffe4e6", text: "#be123c" },
  { bg: "#e0f2fe", text: "#0369a1" },
  { bg: "#dcfce7", text: "#15803d" },
];

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = String(text ?? "");
  return div.innerHTML;
}

function hashIndex(str, len) {
  let hash = 0;
  for (let i = 0; i < str.length; i++) hash = (hash * 31 + str.charCodeAt(i)) >>> 0;
  return hash % len;
}

function getInitials(name) {
  return String(name || "")
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase() || "")
    .join("") || "?";
}

function getAvatarColor(name) {
  return AVATAR_COLORS[hashIndex(String(name || ""), AVATAR_COLORS.length)];
}

function getCoursePill(course) {
  return PILL_STYLES[hashIndex(String(course || ""), PILL_STYLES.length)];
}

function setTheme(theme) {
  if (theme === "indigo") {
    document.body.removeAttribute("data-theme");
  } else {
    document.body.setAttribute("data-theme", theme);
  }
  localStorage.setItem("eduflow_theme", theme);
}

function showToast(text, type = "success") {
  let container = document.getElementById("toastContainer");
  if (!container) {
    container = document.createElement("div");
    container.id = "toastContainer";
    container.className = "toast-container";
    document.body.appendChild(container);
  }
  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.textContent = text;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 3200);
}

function renderNavbar(activePage) {
  const links = [
    { href: "/", label: "Dashboard", key: "dashboard" },
    { href: "/directory", label: "Students", key: "directory" },
    { href: "/add", label: "Add Student", key: "add" },
    { href: "/courses", label: "Courses", key: "courses" },
  ];

  const header = document.getElementById("navbarMount");
  if (!header) return;

  header.innerHTML = `
    <header class="navbar">
      <div class="nav-inner">
        <a href="/" class="brand">
          <div class="brand-logo">EF</div>
          <div>
            <h1>EduFlow · Student Portal</h1>
            <p>Multi-Page FastAPI CRUD Website</p>
          </div>
        </a>
        <nav class="nav-links" aria-label="Primary navigation">
          ${links
            .map(
              (item) =>
                `<a href="${item.href}" class="nav-link ${item.key === activePage ? "active" : ""}">${item.label}</a>`
            )
            .join("")}
        </nav>
        <div class="nav-controls">
          <div class="theme-switcher" title="Switch color theme">
            <span>Theme:</span>
            <button type="button" class="theme-dot indigo" onclick="setTheme('indigo')" aria-label="Indigo"></button>
            <button type="button" class="theme-dot teal" onclick="setTheme('teal')" aria-label="Teal"></button>
            <button type="button" class="theme-dot sunset" onclick="setTheme('sunset')" aria-label="Sunset"></button>
          </div>
          <div id="apiStatus" class="status-pill">
            <span class="status-dot"></span>
            <span id="apiStatusText">Connecting...</span>
          </div>
        </div>
      </div>
    </header>
  `;
}

function setConnectionStatus(online) {
  const pill = document.getElementById("apiStatus");
  const text = document.getElementById("apiStatusText");
  if (!pill || !text) return;
  pill.classList.toggle("online", online);
  pill.classList.toggle("offline", !online);
  text.textContent = online ? "Backend Online" : "Backend Offline";
}

async function fetchStudents() {
  try {
    const res = await fetch(`${API_URL}/students`);
    if (!res.ok) throw new Error("Failed to load students");
    const data = await res.json();
    setConnectionStatus(true);
    return data;
  } catch (err) {
    setConnectionStatus(false);
    showToast("Cannot reach FastAPI backend.", "error");
    return [];
  }
}

setTheme(localStorage.getItem("eduflow_theme") || "indigo");
