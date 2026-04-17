const pageMenu = document.getElementById("page-menu");
const pageUpload = document.getElementById("page-upload");
const pageAsk = document.getElementById("page-ask");
const goUpload = document.getElementById("goUpload");
const goAsk = document.getElementById("goAsk");
const backFromUpload = document.getElementById("backFromUpload");
const backFromAsk = document.getElementById("backFromAsk");

const fileInput = document.getElementById("fileInput");
const uploadBtn = document.getElementById("uploadBtn");
const uploadStatus = document.getElementById("uploadStatus");
const questionEl = document.getElementById("question");
const askBtn = document.getElementById("askBtn");
const askStatus = document.getElementById("askStatus");
const answerHeadingEl = document.getElementById("answerHeading");
const answerEl = document.getElementById("answer");

const API_BASE = (import.meta.env.VITE_API_BASE || "").replace(/\/$/, "");

function apiBaseHint() {
  if (!API_BASE) {
    return "API base URL is empty. Configure VITE_API_BASE for deployed frontend.";
  }
  return `Check VITE_API_BASE: ${API_BASE}`;
}

function apiUrl(path) {
  const p = path.startsWith("/") ? path : `/${path}`;
  if (API_BASE) return `${API_BASE}${p}`;
  return p;
}

function formatFetchError(err) {
  const msg = String(err?.message || err);
  if (msg === "Failed to fetch" || msg.includes("NetworkError")) {
    return `Connection failed. ${apiBaseHint()}`;
  }
  if (msg.includes("CORS")) {
    return `Request blocked by CORS. Add this frontend origin to FRONTEND_ORIGINS. ${apiBaseHint()}`;
  }
  return msg;
}

/** FastAPI may return `detail` as a string or a validation error array. */
function detailFromResponse(data, fallback) {
  const d = data?.detail;
  if (typeof d === "string") return d;
  if (Array.isArray(d) && d.length) {
    const parts = d
      .map((item) => (item && typeof item === "object" && item.msg ? String(item.msg) : null))
      .filter(Boolean);
    if (parts.length) return parts.join(" ");
  }
  return fallback;
}

function setUploadStatus(message, tone) {
  uploadStatus.textContent = message;
  uploadStatus.classList.remove("is-success", "is-error", "is-busy");
  if (tone === "success") uploadStatus.classList.add("is-success");
  else if (tone === "error") uploadStatus.classList.add("is-error");
  else if (tone === "busy") uploadStatus.classList.add("is-busy");
}

function setAnswerVisible(visible) {
  answerHeadingEl.hidden = !visible;
  answerEl.hidden = !visible;
}

async function checkHealth() {
  const r = await fetch(apiUrl("/api/health"));
  if (!r.ok) throw new Error("Service unavailable.");
  return r.json();
}

function showPage(name) {
  const pages = { menu: pageMenu, upload: pageUpload, ask: pageAsk };
  for (const el of Object.values(pages)) {
    el.hidden = true;
  }
  const target = pages[name];
  target.hidden = false;
  if (history.replaceState) {
    history.replaceState(null, "", name === "menu" ? "#" : `#${name}`);
  }
}

function routeFromHash() {
  const h = (location.hash || "#").slice(1).toLowerCase();
  if (h === "upload") showPage("upload");
  else if (h === "ask") showPage("ask");
  else showPage("menu");
}

goUpload.addEventListener("click", () => showPage("upload"));
goAsk.addEventListener("click", () => showPage("ask"));
backFromUpload.addEventListener("click", () => showPage("menu"));
backFromAsk.addEventListener("click", () => showPage("menu"));
window.addEventListener("hashchange", routeFromHash);

uploadBtn.addEventListener("click", async () => {
  setUploadStatus("", null);

  const files = fileInput.files;
  if (!files?.length) {
    setUploadStatus("Select .txt or .pdf files.", "error");
    return;
  }

  const fd = new FormData();
  for (const f of files) {
    fd.append("files", f, f.name);
  }

  uploadBtn.disabled = true;
  setUploadStatus("Ingesting…", "busy");

  try {
    await checkHealth();
    const res = await fetch(apiUrl("/api/upload"), { method: "POST", body: fd });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(detailFromResponse(data, res.statusText || "Upload failed"));
    }
    const n = data.ingested_files ?? 0;
    const c = data.chunks_added ?? 0;
    if (c === 0) {
      setUploadStatus(
        `Received ${n} file(s), but no chunks were added. The file may be empty or unreadable.`,
        "error",
      );
    } else {
      const fileWord = n === 1 ? "file" : "files";
      const chunkWord = c === 1 ? "chunk" : "chunks";
      setUploadStatus(`Done. Ingested ${n} ${fileWord}, ${c} ${chunkWord} added.`, "success");
    }
    fileInput.value = "";
  } catch (e) {
    setUploadStatus(formatFetchError(e), "error");
  } finally {
    uploadBtn.disabled = false;
  }
});

askBtn.addEventListener("click", async () => {
  askStatus.textContent = "";
  answerEl.textContent = "";
  setAnswerVisible(false);

  const question = questionEl.value.trim();
  if (!question) {
    askStatus.textContent = "Enter a question:";
    return;
  }

  askBtn.disabled = true;
  askStatus.textContent = "";

  try {
    await checkHealth();
    const res = await fetch(apiUrl("/api/ask"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(
        typeof data.detail === "string"
          ? data.detail
          : JSON.stringify(data.detail || data) || res.statusText,
      );
    }
    const answer = (data.answer ?? "").trim();
    if (answer) {
      answerEl.textContent = answer;
      setAnswerVisible(true);
      askStatus.textContent = "";
    } else {
      askStatus.textContent = "No answer generated.";
    }
  } catch (e) {
    askStatus.textContent = formatFetchError(e);
    setAnswerVisible(false);
  } finally {
    askBtn.disabled = false;
  }
});

routeFromHash();
