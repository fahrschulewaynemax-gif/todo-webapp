/* ==================================================================
   AUFGABEN-MANAGER — Frontend-Logik
   Kommuniziert per fetch() mit der Flask-REST-API (/api/tasks)
   ================================================================== */

let tasks = [];

const STATUS_LABEL = {
  open: "Offen",
  in_progress: "In Bearbeitung",
  done: "Fertig",
};

// ---------------------------------------------------------------
// Hilfsfunktionen
// ---------------------------------------------------------------
function escHtml(str) {
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

async function api(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data.error || `Fehler ${res.status}`);
  }
  return res.json();
}

// ---------------------------------------------------------------
// Daten laden
// ---------------------------------------------------------------
async function loadTasks() {
  try {
    tasks = await api("/api/tasks");
    render();
  } catch (err) {
    console.error("Konnte Aufgaben nicht laden:", err);
  }
}

// ---------------------------------------------------------------
// Aufgabe hinzufügen
// ---------------------------------------------------------------
async function addTask() {
  const inp = document.getElementById("inp");
  const title = inp.value.trim();

  if (!title) {
    flashInputError(inp);
    return;
  }

  const addBtn = document.getElementById("addBtn");
  addBtn.disabled = true;

  try {
    const task = await api("/api/tasks", {
      method: "POST",
      body: JSON.stringify({ title }),
    });
    tasks.unshift(task);
    inp.value = "";
    render();
    inp.focus();
  } catch (err) {
    flashInputError(inp);
  } finally {
    addBtn.disabled = false;
  }
}

function flashInputError(inp) {
  inp.style.borderColor = "var(--danger)";
  inp.style.boxShadow = "0 0 0 3px var(--danger-bg)";
  setTimeout(() => {
    inp.style.borderColor = "";
    inp.style.boxShadow = "";
  }, 600);
}

// ---------------------------------------------------------------
// Status ändern
// ---------------------------------------------------------------
async function setStatus(id, status) {
  try {
    const updated = await api(`/api/tasks/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
    const idx = tasks.findIndex((t) => t.id === id);
    if (idx !== -1) tasks[idx] = updated;
    render();
  } catch (err) {
    console.error(err);
  }
}

// ---------------------------------------------------------------
// Titel bearbeiten (inline)
// ---------------------------------------------------------------
async function editTitle(id, newTitle) {
  const trimmed = newTitle.trim();
  const task = tasks.find((t) => t.id === id);
  if (!task) return;

  if (!trimmed || trimmed === task.title) {
    render(); // ggf. zurücksetzen, falls leer
    return;
  }

  try {
    const updated = await api(`/api/tasks/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ title: trimmed }),
    });
    const idx = tasks.findIndex((t) => t.id === id);
    if (idx !== -1) tasks[idx] = updated;
    renderStats(); // Titel selbst muss nicht neu gerendert werden
  } catch (err) {
    render();
  }
}

// ---------------------------------------------------------------
// Aufgabe löschen
// ---------------------------------------------------------------
async function deleteTask(id) {
  const card = document.getElementById(`c-${id}`);
  if (card) {
    card.style.transition = "opacity 0.15s, transform 0.15s";
    card.style.opacity = "0";
    card.style.transform = "scale(0.97)";
  }

  try {
    await api(`/api/tasks/${id}`, { method: "DELETE" });
    tasks = tasks.filter((t) => t.id !== id);
    setTimeout(render, 120);
  } catch (err) {
    console.error(err);
    render();
  }
}

// ---------------------------------------------------------------
// Rendering: einzelne Karte
// ---------------------------------------------------------------
function cardHTML(t) {
  const buttons = [];

  if (t.status === "open") {
    buttons.push(
      `<button class="btn-sm warn" onclick="setStatus(${t.id},'in_progress')"><i class="ti ti-player-play" aria-hidden="true"></i>Starten</button>`
    );
    buttons.push(
      `<button class="btn-sm success" onclick="setStatus(${t.id},'done')"><i class="ti ti-check" aria-hidden="true"></i>Fertig</button>`
    );
  } else if (t.status === "in_progress") {
    buttons.push(
      `<button class="btn-sm" onclick="setStatus(${t.id},'open')"><i class="ti ti-arrow-left" aria-hidden="true"></i>Zurück</button>`
    );
    buttons.push(
      `<button class="btn-sm success" onclick="setStatus(${t.id},'done')"><i class="ti ti-check" aria-hidden="true"></i>Fertig</button>`
    );
  } else {
    buttons.push(
      `<button class="btn-sm info" onclick="setStatus(${t.id},'open')"><i class="ti ti-refresh" aria-hidden="true"></i>Erneut öffnen</button>`
    );
  }

  return `
    <div class="card" id="c-${t.id}">
      <div class="card-title${t.status === "done" ? " done" : ""}"
           contenteditable="true"
           onblur="editTitle(${t.id}, this.innerText)"
           onkeydown="if(event.key==='Enter'){event.preventDefault();this.blur();}"
      >${escHtml(t.title)}</div>
      <div class="card-date"><i class="ti ti-clock" aria-hidden="true"></i>${t.created_at}</div>
      <div class="card-footer">
        ${buttons.join("")}
        <span class="spacer"></span>
        <button class="btn-sm danger" onclick="deleteTask(${t.id})" aria-label="Löschen">
          <i class="ti ti-trash" aria-hidden="true"></i>
        </button>
      </div>
    </div>`;
}

// ---------------------------------------------------------------
// Rendering: Spalten
// ---------------------------------------------------------------
function render() {
  const cols = { open: [], in_progress: [], done: [] };
  tasks.forEach((t) => {
    if (cols[t.status]) cols[t.status].push(t);
  });

  const emptyConfig = {
    open: { icon: "ti-inbox", label: "Keine offenen Aufgaben" },
    in_progress: { icon: "ti-hourglass", label: "Nichts in Bearbeitung" },
    done: { icon: "ti-mood-smile", label: "Noch nichts erledigt" },
  };

  Object.keys(cols).forEach((status) => {
    const el = document.getElementById(`col-${status}`);
    const cnt = document.getElementById(`cnt-${status}`);
    cnt.textContent = cols[status].length;

    if (cols[status].length === 0) {
      const cfg = emptyConfig[status];
      el.innerHTML = `<div class="empty"><i class="ti ${cfg.icon}" aria-hidden="true"></i>${cfg.label}</div>`;
    } else {
      el.innerHTML = cols[status].map(cardHTML).join("");
    }
  });

  renderStats(cols);
}

// ---------------------------------------------------------------
// Rendering: Statistik-Kacheln
// ---------------------------------------------------------------
function renderStats(cols) {
  if (!cols) {
    cols = { open: [], in_progress: [], done: [] };
    tasks.forEach((t) => {
      if (cols[t.status]) cols[t.status].push(t);
    });
  }

  const total = tasks.length;
  const done = cols.done.length;
  const wip = cols.in_progress.length;
  const open = cols.open.length;
  const pct = total ? Math.round((done / total) * 100) : 0;

  const stats = [
    { dot: "var(--accent)", num: open, lbl: "Offen", icon: "ti-circle-dot" },
    { dot: "var(--warn)", num: wip, lbl: "In Bearbeitung", icon: "ti-loader" },
    { dot: "var(--success)", num: `${done} / ${total}`, lbl: `Erledigt (${pct}%)`, icon: "ti-circle-check" },
  ];

  document.getElementById("stats").innerHTML = stats
    .map(
      (s) => `
      <div class="stat">
        <span class="stat-dot" style="background:${s.dot}"></span>
        <div class="stat-info">
          <div class="stat-num">${s.num}</div>
          <div class="stat-lbl"><i class="ti ${s.icon}" aria-hidden="true"></i>${s.lbl}</div>
        </div>
      </div>`
    )
    .join("");
}

// ---------------------------------------------------------------
// Initialisierung
// ---------------------------------------------------------------
document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("addBtn").addEventListener("click", addTask);
  document.getElementById("inp").addEventListener("keydown", (e) => {
    if (e.key === "Enter") addTask();
  });
  loadTasks();
});
