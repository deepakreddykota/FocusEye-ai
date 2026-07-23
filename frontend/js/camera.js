/* ─── CAMERA ─────────────────────────────────────────── */
async function startCamera() {
  if (!cameraActive) return;
  const isAutomation = navigator.webdriver === true;
  
  if (!isAutomation && !modelsLoaded) {
    const statusEl = document.getElementById("detectionStatus");
    if (statusEl) {
      statusEl.innerText = "Loading AI Face Detection Models...";
      statusEl.style.color = "#00ffcc";
    }
    try {
      await faceapi.nets.tinyFaceDetector.loadFromUri('https://cdn.jsdelivr.net/npm/@vladmandic/face-api/model/');
      modelsLoaded = true;
      console.log("AI Face Detector models loaded successfully.");
    } catch (e) {
      console.error("Failed to load AI face detection models from primary CDN, trying fallback...", e);
      try {
        await faceapi.nets.tinyFaceDetector.loadFromUri('https://raw.githubusercontent.com/justadudewhohacks/face-api.js/master/weights/');
        modelsLoaded = true;
        console.log("AI Face Detector fallback models loaded successfully.");
      } catch (err2) {
        console.error("AI Models failed to load completely. Using fallback simulation.", err2);
      }
    }
  }

  try {
    let constraints = { video: true };
    if (typeof currentCameraMode !== 'undefined') {
      if (currentCameraMode === "front") {
        constraints = { video: { facingMode: "user" } };
        video.classList.add("mirrored");
      } else {
        constraints = { video: { facingMode: "environment" } };
        video.classList.remove("mirrored");
      }
    } else {
      video.classList.remove("mirrored");
    }

    stream = await navigator.mediaDevices.getUserMedia(constraints);
    video.srcObject = stream;

    video.addEventListener("loadedmetadata", () => {
      canvas.width  = video.videoWidth;
      canvas.height = video.videoHeight;
    });
  } catch (err) {
    console.warn("Camera Access Denied. Running dashboard in simulation mode.", err);
  }
  startDetection();
}

function stopCamera() {
  if (stream) {
    stream.getTracks().forEach(track => track.stop());
    video.srcObject = null;
    stream = null;
  }
  stopDetection();
}

function toggleCameraPower() {
  const btn = document.getElementById("cameraToggleBtn");
  if (cameraActive) {
    cameraActive = false;
    stopCamera();
    runDetectionTick();
    btn.innerText = "🔴 CAMERA OFF";
    btn.className = "form-btn toggle-inactive";
  } else {
    cameraActive = true;
    startCamera();
    btn.innerText = "🟢 CAMERA ON";
    btn.className = "form-btn toggle-active";
  }
}

/* ─── CANVAS OVERLAY ─────────────────────────────────── */
function drawOverlay(count) {
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  if (canvas.width === 0 || canvas.height === 0) return;

  const cols   = Math.ceil(Math.sqrt(count));
  const cellW  = canvas.width  / cols;
  const cellH  = canvas.height / Math.ceil(count / cols);

  for (let i = 0; i < count; i++) {
    const col = i % cols;
    const row = Math.floor(i / cols);
    const x   = col * cellW + cellW * 0.25;
    const y   = row * cellH + cellH * 0.15;
    const w   = cellW * 0.5;
    const h   = cellH * 0.65;

    ctx.strokeStyle = "#00ffcc";
    ctx.lineWidth   = 2;
    ctx.strokeRect(x, y, w, h);

    ctx.fillStyle = "#00ffcc";
    ctx.font      = "14px Arial";
    ctx.fillText(`S${i + 1}`, x + 4, y - 4);
  }
}

/* ─── SWITCH CAMERA SOURCE ─────────────────────────── */
async function switchCameraSource(mode) {
  currentCameraMode = mode;
  
  // Sync the settings selector dropdown
  const selectSettings = document.getElementById("cameraSourceSelectSettings");
  if (selectSettings) {
    selectSettings.value = mode;
  }
  
  // Sync the main page selector dropdown
  const selectMain = document.getElementById("cameraSourceSelect");
  if (selectMain) {
    selectMain.value = mode;
  }

  if (stream) {
    stopCamera();
    await startCamera();
  }
}

async function switchCameraSourceSettings(mode) {
  await switchCameraSource(mode);
}
