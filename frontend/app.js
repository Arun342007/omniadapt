if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/service-worker.js");
}

const STUDENT_ID = "arun01";
const LESSON_ID = 1;
const CORRECT_ANSWER = "answer-b";
const QUEUE_KEY = "omniadapt-pending-answers";

let startTime = Date.now();

// ---------- The offline outbox (localStorage) ----------

function loadQueue() {
  return JSON.parse(localStorage.getItem(QUEUE_KEY) || "[]");
}

function saveQueue(queue) {
  localStorage.setItem(QUEUE_KEY, JSON.stringify(queue));
}

function queueAnswer(isCorrect) {
  const queue = loadQueue();
  queue.push({
    client_id: crypto.randomUUID(),
    student_id: STUDENT_ID,
    lesson_id: LESSON_ID,
    is_correct: isCorrect,
    time_taken_seconds: (Date.now() - startTime) / 1000,
  });
  saveQueue(queue);
  updateStatus();
}

// ---------- Sending the queue to the server ----------

async function syncQueue() {
  if (!navigator.onLine) {
    updateStatus();
    return;
  }

  const stillPending = [];
  for (const answer of loadQueue()) {
    try {
      const response = await fetch("/answers", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(answer),
      });
      if (!response.ok) stillPending.push(answer);
    } catch (error) {
      // Network failed mid-way: keep this answer for next time
      stillPending.push(answer);
    }
  }

  saveQueue(stillPending);
  updateStatus();
  showProgress();
}

// ---------- Screen updates ----------

function updateStatus() {
  const pending = loadQueue().length;
  document.getElementById("status").textContent =
    pending === 0 ? "All answers saved." : `${pending} answer(s) waiting to sync.`;
}

async function loadLesson() {
  try {
    const response = await fetch(`/lessons/${LESSON_ID}`);
    const lesson = await response.json();
    document.getElementById("lesson-title").textContent = lesson.title;
    document.getElementById("lesson-content").textContent = lesson.content;
  } catch (error) {
    document.getElementById("lesson-title").textContent = "Lesson unavailable offline";
  }
}

async function showProgress() {
  try {
    const response = await fetch(`/progress/${STUDENT_ID}`);
    const data = await response.json();
    document.getElementById("progress").textContent =
      `Your accuracy so far: ${data.accuracy_percent}% (${data.total_answers} answers)`;
  } catch (error) {
    document.getElementById("progress").textContent = "Progress will update when you're online.";
  }
}

// ---------- Buttons and connection events ----------

document.querySelectorAll(".option").forEach((button) => {
  button.addEventListener("click", () => {
    const isCorrect = button.id === CORRECT_ANSWER;
    document.getElementById("feedback").textContent =
      isCorrect ? "Correct! Well done." : "Not quite. Try the next lesson.";
    queueAnswer(isCorrect);   // save locally first, always
    syncQueue();              // then try to send
  });
});

window.addEventListener("online", syncQueue);

loadLesson();
syncQueue();

const SETTINGS_KEY = "omniadapt-settings";

function loadSettings() {
  return JSON.parse(localStorage.getItem(SETTINGS_KEY) || '{"size":16,"contrast":false,"dyslexia":false}');
}

function applySettings(settings) {
  document.body.style.setProperty("--text-size", settings.size + "px");
  document.body.classList.toggle("high-contrast", settings.contrast);
  document.body.classList.toggle("dyslexia-font", settings.dyslexia);
  localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings));
}

const settings = loadSettings();
applySettings(settings);

document.getElementById("bigger-text").addEventListener("click", () => {
  settings.size = Math.min(settings.size + 2, 28);
  applySettings(settings);
});

document.getElementById("smaller-text").addEventListener("click", () => {
  settings.size = Math.max(settings.size - 2, 12);
  applySettings(settings);
});

document.getElementById("high-contrast").addEventListener("click", () => {
  settings.contrast = !settings.contrast;
  applySettings(settings);
});

document.getElementById("dyslexia-font").addEventListener("click", () => {
  settings.dyslexia = !settings.dyslexia;
  applySettings(settings);
});