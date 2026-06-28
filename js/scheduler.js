// TIMER SCHEDULER
function toggleSchedulerTimer() {
  const btn = document.getElementById("schedulerStartBtn");
  if (schedulerTimer) {
    clearInterval(schedulerTimer);
    schedulerTimer = null;
    btn.innerText = "▶️ Start Session";
    logSchedulerEvent("Lecture session paused manually.");
  } else {
    if (schedulerSecondsLeft <= 0) {
      const mins = parseInt(document.getElementById("schedulerMinutesInput").value);
      if (isNaN(mins) || mins < 1) return;
      schedulerSecondsLeft = mins * 60;
    }
    btn.innerText = "⏸️ Pause Session";
    logSchedulerEvent(`Session started: ${Math.floor(schedulerSecondsLeft / 60)} minutes remaining.`);
    schedulerTimer = setInterval(() => {
      if (schedulerSecondsLeft <= 0) {
        clearInterval(schedulerTimer);
        schedulerTimer = null;
        btn.innerText = "▶️ Start Session";
        logSchedulerEvent("Session completed.");
        alert("⏰ Classroom Lecture Timer Finished!");
        return;
      }
      schedulerSecondsLeft--;
      updateSchedulerTimerDisplay();
    }, 1000);
  }
}

function updateSchedulerTimerDisplay() {
  const m = Math.floor(schedulerSecondsLeft / 60).toString().padStart(2, "0");
  const s = (schedulerSecondsLeft % 60).toString().padStart(2, "0");
  document.getElementById("schedulerTimerDisplay").innerText = `${m}:${s}`;
}

function logSchedulerEvent(msg) {
  const logEl = document.getElementById("schedulerLog");
  if (!logEl) return;
  const time = new Date().toLocaleTimeString();
  logEl.innerHTML += `<div>[${time}] ${msg}</div>`;
  logEl.scrollTop = logEl.scrollHeight;
}
