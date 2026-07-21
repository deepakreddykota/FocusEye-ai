// EMOTION HISTOGRAM
function renderEmotions(counter, total) {
  const container = document.getElementById("emotionsDistribution");
  if (!container) return;
  container.innerHTML = "";
  emotions.forEach(emotion => {
    const count = counter[emotion] || 0;
    const percent = total > 0 ? Math.round((count / total) * 100) : 0;
    container.innerHTML += `
      <div class="emotion-row">
        <div class="emotion-label">${emotion}</div>
        <div class="emotion-bar-bg">
          <div class="emotion-bar-fill" style="width:${percent}%"></div>
        </div>
        <div class="emotion-percent">${percent}%</div>
      </div>
    `;
  });
}

// EYE GAZE HEATMAP CANVAS
function drawGazeMap() {
  const canvasGaze = document.getElementById("gazeTrackerCanvas");
  if (!canvasGaze) return;
  const ctx = canvasGaze.getContext("2d");
  ctx.clearRect(0, 0, canvasGaze.width, canvasGaze.height);

  // Draw simulated screen area
  ctx.strokeStyle = "#12263a";
  ctx.lineWidth = 4;
  ctx.strokeRect(10, 10, canvasGaze.width - 20, canvasGaze.height - 20);

  // Calculate random gaze coordinates
  const x = Math.random() * (canvasGaze.width - 60) + 30;
  const y = Math.random() * (canvasGaze.height - 60) + 30;

  // Draw Gaze pointer circle
  ctx.beginPath();
  ctx.arc(x, y, 15, 0, 2 * Math.PI);
  ctx.fillStyle = "rgba(0, 255, 204, 0.5)";
  ctx.fill();
  ctx.strokeStyle = "#00ffcc";
  ctx.lineWidth = 2;
  ctx.stroke();

  // Draw focus percentages
  const boardFocus = Math.floor(Math.random() * 30) + 65; // 65-95%
  document.getElementById("blackboardFocusText").innerText = `${boardFocus}%`;
  document.getElementById("deviceFocusText").innerText = `${100 - boardFocus}%`;
}

// AI INSIGHTS
function renderAIInsights(avg) {
  const list = document.getElementById("aiInsightsList");
  if (!list) return;
  list.innerHTML = "";
  let insights = [];
  if (avg > 75) {
    insights = [
      { icon: "💡", title: "Focus Levels Excellent", desc: "Attention is very high. Maintain the current lecturing speed." },
      { icon: "📈", title: "Apply Challenge", desc: "Perfect window to introduce complex tasks or self-evaluation quizzes." }
    ];
  } else if (avg > 50) {
    insights = [
      { icon: "🚨", title: "Interactive Trigger Needed", desc: "Attention is drifting. Consider launching an active polling session." },
      { icon: "🧘", title: "Stretching Interval", desc: "Sleepy emotion classifications detected. Introduce a 1-minute stretch check." }
    ];
  } else {
    insights = [
      { icon: "🛑", title: "Low Focus Warning", desc: "Classroom engagement level has dropped below critical minimum." },
      { icon: "🎯", title: "Engagement Shift Required", desc: "High distraction levels detected. Shift to group activities or interactive maps." }
    ];
  }
  insights.forEach(item => {
    list.innerHTML += `
      <div class="insight-card">
        <span class="insight-icon">${item.icon}</span>
        <div class="insight-content">
          <h3>${item.title}</h3>
          <p>${item.desc}</p>
        </div>
      </div>
    `;
  });
}

// THRESHOLD ALERTS
function updateThreshold(val) {
  alertThreshold = parseInt(val);
  document.getElementById("thresholdVal").innerText = `${alertThreshold}%`;
}

function checkFocusAlertThreshold(avg) {
  if (avg < alertThreshold && document.getElementById("soundAlertCheckbox")?.checked) {
    console.warn(`[Alert] Engagement level (${avg}%) dropped below threshold (${alertThreshold}%)!`);
  }
}

function triggerSimulatedAlert() {
  alert(`🚨 Distraction Alert! Classroom engagement level has dropped below your set threshold of ${alertThreshold}%!`);
}
