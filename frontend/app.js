if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/service-worker.js");
}
const STUDENT_ID = "arun01";
const LESSON_ID = 1;
const CORRECT_ANSWER = "answer-b";

let startTime = Date.now();

async function loadLesson() {
  const response = await fetch(`/lessons/${LESSON_ID}`);
  const lesson = await response.json();
  document.getElementById("lesson-title").textContent = lesson.title;
  document.getElementById("lesson-content").textContent = lesson.content;
}

async function saveAnswer(isCorrect) {
  const seconds = (Date.now() - startTime) / 1000;
  await fetch("/answers", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      student_id: STUDENT_ID,
      lesson_id: LESSON_ID,
      is_correct: isCorrect,
      time_taken_seconds: seconds,
    }),
  });
}

document.querySelectorAll(".option").forEach((button) => {
  button.addEventListener("click", async () => {
    const isCorrect = button.id === CORRECT_ANSWER;
    document.getElementById("feedback").textContent =
      isCorrect ? "Correct! Well done." : "Not quite. Try the next lesson.";
    await saveAnswer(isCorrect);
    showProgress();
  });
});


async function showProgress() {
  const response = await fetch(`/progress/${STUDENT_ID}`);
  const data = await response.json();
  document.getElementById("progress").textContent =
    `Your accuracy so far: ${data.accuracy_percent}% (${data.total_answers} answers)`;
}

loadLesson();
showProgress();