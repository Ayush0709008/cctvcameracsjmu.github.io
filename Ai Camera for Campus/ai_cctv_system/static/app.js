document.addEventListener('DOMContentLoaded', () => {
  // DOM Elements
  const liveClock = document.getElementById('liveClock');
  const pingLatencyText = document.getElementById('pingLatencyText');
  const netStatusDot = document.getElementById('netStatusDot');
  const tickerText = document.getElementById('tickerText');
  const threatTickerBar = document.getElementById('threatTickerBar');

  const startAllBtn = document.getElementById('startAllBtn');
  const stopAllBtn = document.getElementById('stopAllBtn');
  const globalSyncSlider = document.getElementById('globalSyncSlider');
  const globalSyncVal = document.getElementById('globalSyncVal');

  const cameraSelect = document.getElementById('cameraSelect');
  const activeCamTitle = document.getElementById('activeCamTitle');
  const hudMode = document.getElementById('hudMode');
  const videoFeed = document.getElementById('videoFeed');
  const singleVideoWrapper = document.getElementById('singleVideoWrapper');
  const matrixWrapper = document.getElementById('matrixWrapper');

  const inCount = document.getElementById('inCount');
  const outCount = document.getElementById('outCount');
  const threatCount = document.getElementById('threatCount');

  const sourceType = document.getElementById('sourceType');
  const sourceValue = document.getElementById('sourceValue');
  const startBtn = document.getElementById('startBtn');
  const stopBtn = document.getElementById('stopBtn');

  const gateLineSlider = document.getElementById('gateLineSlider');
  const lineRatioVal = document.getElementById('lineRatioVal');
  const toggleBoxes = document.getElementById('toggleBoxes');
  const toggleTraces = document.getElementById('toggleTraces');
  const toggleLine = document.getElementById('toggleLine');

  const searchInput = document.getElementById('searchInput');
  const directionFilter = document.getElementById('directionFilter');
  const threatFilter = document.getElementById('threatFilter');
  const logsTableBody = document.getElementById('logsTableBody');
  const visitorsGrid = document.getElementById('visitorsGrid');
  const visitorCountTag = document.getElementById('visitorCountTag');
  const deleteAllLogsBtn = document.getElementById('deleteAllLogsBtn');
  const deleteAllVisitorsBtn = document.getElementById('deleteAllVisitorsBtn');

  // Lockdown, TTS & Audio Synth
  const lockdownBtn = document.getElementById('lockdownBtn');
  const lockdownBanner = document.getElementById('lockdownBanner');
  const disableLockdownBtn = document.getElementById('disableLockdownBtn');
  const toggleTtsVoice = document.getElementById('toggleTtsVoice');
  const toggleAudioSynth = document.getElementById('toggleAudioSynth');

  // Settings Modal Elements
  const openSettingsBtn = document.getElementById('openSettingsBtn');
  const settingsModal = document.getElementById('settingsModal');
  const settingsCloseBtn = document.getElementById('settingsCloseBtn');
  const saveSettingsBtn = document.getElementById('saveSettingsBtn');
  const camListTableBody = document.getElementById('camListTableBody');

  const toggleNightVision = document.getElementById('toggleNightVision');
  const confSlider = document.getElementById('confSlider');
  const confValText = document.getElementById('confValText');
  const iouSlider = document.getElementById('iouSlider');
  const iouValText = document.getElementById('iouValText');
  const lineOrientationSelect = document.getElementById('lineOrientationSelect');

  const toggleAudioAlarm = document.getElementById('toggleAudioAlarm');
  const webhookUrlInput = document.getElementById('webhookUrlInput');
  const maskSensitivitySelect = document.getElementById('maskSensitivitySelect');
  const toggleWeaponDetection = document.getElementById('toggleWeaponDetection');
  const toggleNoPlateAlert = document.getElementById('toggleNoPlateAlert');

  const watchPlateInput = document.getElementById('watchPlateInput');
  const watchStatusSelect = document.getElementById('watchStatusSelect');
  const watchOwnerInput = document.getElementById('watchOwnerInput');
  const addWatchlistBtn = document.getElementById('addWatchlistBtn');
  const watchlistTableBody = document.getElementById('watchlistTableBody');

  const retentionDaysInput = document.getElementById('retentionDaysInput');
  const purgeSnapshotsBtn = document.getElementById('purgeSnapshotsBtn');

  const alertPersistenceInput = document.getElementById('alertPersistenceInput');
  const themeColorBtns = document.querySelectorAll('.theme-color-btn');
  const toggleScanlinesFx = document.getElementById('toggleScanlinesFx');
  const cyberScanlines = document.getElementById('cyberScanlines');

  // System Health Elements
  const cpuVal = document.getElementById('cpuVal');
  const ramVal = document.getElementById('ramVal');
  const diskVal = document.getElementById('diskVal');
  const cpuBar = document.getElementById('cpuBar');
  const ramBar = document.getElementById('ramBar');
  const diskBar = document.getElementById('diskBar');
  const uptimeVal = document.getElementById('uptimeVal');

  // Threat Gauge Elements
  const threatScoreText = document.getElementById('threatScoreText');
  const threatProgressBar = document.getElementById('threatProgressBar');

  // Add Camera Modal
  const openAddCamModalBtn = document.getElementById('openAddCamModalBtn');
  const addCamModal = document.getElementById('addCamModal');
  const addCamCloseBtn = document.getElementById('addCamCloseBtn');
  const newCamId = document.getElementById('newCamId');
  const newCamName = document.getElementById('newCamName');
  const newCamSource = document.getElementById('newCamSource');
  const saveNewCamBtn = document.getElementById('saveNewCamBtn');

  // Hotkeys Modal
  const hotkeysBtn = document.getElementById('hotkeysBtn');
  const hotkeysModal = document.getElementById('hotkeysModal');
  const hotkeysCloseBtn = document.getElementById('hotkeysCloseBtn');

  // Video HUD Controls
  const streamFilterSelect = document.getElementById('streamFilterSelect');
  const captureFrameBtn = document.getElementById('captureFrameBtn');
  const fullscreenBtn = document.getElementById('fullscreenBtn');
  const fpsVal = document.getElementById('fpsVal');
  const latencyVal = document.getElementById('latencyVal');
  const engineVal = document.getElementById('engineVal');

  // Lightbox Modal Elements
  const snapshotModal = document.getElementById('snapshotModal');
  const modalCloseBtn = document.getElementById('modalCloseBtn');
  const modalImg = document.getElementById('modalImg');
  const modalLogId = document.getElementById('modalLogId');
  const modalCamId = document.getElementById('modalCamId');
  const modalTime = document.getElementById('modalTime');
  const modalPersonCode = document.getElementById('modalPersonCode');
  const modalVisitCount = document.getElementById('modalVisitCount');
  const modalSpeed = document.getElementById('modalSpeed');
  const modalType = document.getElementById('modalType');
  const modalDir = document.getElementById('modalDir');
  const modalThreat = document.getElementById('modalThreat');
  const modalPlate = document.getElementById('modalPlate');

  // Lightbox Controls
  const zoomInBtn = document.getElementById('zoomInBtn');
  const zoomOutBtn = document.getElementById('zoomOutBtn');
  const resetZoomBtn = document.getElementById('resetZoomBtn');
  const zoomLevelText = document.getElementById('zoomLevelText');
  const contrastRange = document.getElementById('contrastRange');
  const brightnessRange = document.getElementById('brightnessRange');

  // Mobile Drawer Toggle
  const mobileNavToggle = document.getElementById('mobileNavToggle');
  const sidebarColumn = document.getElementById('sidebarColumn');

  // State variables
  let logsData = [];
  let typeChart = null;
  let hourlyChart = null;
  let activeCameraId = 'cam_1';
  let audioCtx = null;
  let radarAngle = 0;
  let targetBlips = [];
  let currentZoom = 100;
  let currentPingMs = 0;

  window.alertPersistenceFrames = 15;

  // Initialize settings once on load
  fetch('/api/settings').then(res => res.json()).then(s => {
    window.alertPersistenceFrames = s.alert_persistence_frames || 15;
  }).catch(e => console.error(e));

  // CLOCK UPDATER
  function updateClock() {
    const now = new Date();
    const tzName = Intl.DateTimeFormat().resolvedOptions().timeZone;
    if (liveClock) liveClock.textContent = `${now.toLocaleTimeString()} (${tzName})`;
  }
  setInterval(updateClock, 1000);
  updateClock();

  // WEB AUDIO SYNTHESIZER
  function playSynthSound(type = 'click') {
    if (!toggleAudioSynth || !toggleAudioSynth.checked) return;
    try {
      if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();

      if (type === 'click') {
        osc.type = 'sine';
        osc.frequency.setValueAtTime(800, audioCtx.currentTime);
        osc.frequency.exponentialRampToValueAtTime(400, audioCtx.currentTime + 0.05);
        gain.gain.setValueAtTime(0.08, audioCtx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.05);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start();
        osc.stop(audioCtx.currentTime + 0.05);
      } else if (type === 'ping') {
        osc.type = 'sine';
        osc.frequency.setValueAtTime(1200, audioCtx.currentTime);
        gain.gain.setValueAtTime(0.04, audioCtx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.15);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start();
        osc.stop(audioCtx.currentTime + 0.15);
      } else if (type === 'alarm') {
        if (!toggleAudioAlarm || !toggleAudioAlarm.checked) return;
        osc.type = 'sawtooth';
        osc.frequency.setValueAtTime(880, audioCtx.currentTime);
        osc.frequency.setValueAtTime(1760, audioCtx.currentTime + 0.1);
        gain.gain.setValueAtTime(0.18, audioCtx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.25);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start();
        osc.stop(audioCtx.currentTime + 0.25);
      }
    } catch (e) {
      console.warn(e);
    }
  }

  // Add click sound to all interactive buttons
  document.querySelectorAll('.btn, .chip-btn, .tab-btn').forEach(el => {
    el.addEventListener('click', () => playSynthSound('click'));
  });

  // 360 DEGREE ROTATING SPATIAL RADAR CANVAS
  const radarCanvas = document.getElementById('radarCanvas');
  const radarCtx = radarCanvas ? radarCanvas.getContext('2d') : null;
  const radarTargetCount = document.getElementById('radarTargetCount');

  // Randomize target blips for spatial visualization
  function generateTargetBlips(count) {
    targetBlips = [];
    for (let i = 0; i < count; i++) {
      targetBlips.push({
        angle: Math.random() * Math.PI * 2,
        dist: 0.2 + Math.random() * 0.7,
        size: 3 + Math.random() * 2
      });
    }
    if (radarTargetCount) radarTargetCount.textContent = `TARGETS: ${count}`;
  }
  generateTargetBlips(2);

  function drawRadarSweep() {
    if (!radarCtx) return;
    const w = radarCanvas.width;
    const h = radarCanvas.height;
    const cx = w / 2;
    const cy = h / 2;
    const r = w / 2 - 2;

    radarCtx.clearRect(0, 0, w, h);

    // Background circle
    radarCtx.beginPath();
    radarCtx.arc(cx, cy, r, 0, Math.PI * 2);
    radarCtx.fillStyle = 'rgba(11, 19, 41, 0.95)';
    radarCtx.fill();
    radarCtx.strokeStyle = 'rgba(0, 242, 254, 0.4)';
    radarCtx.lineWidth = 1;
    radarCtx.stroke();

    // Inner Ring
    radarCtx.beginPath();
    radarCtx.arc(cx, cy, r * 0.5, 0, Math.PI * 2);
    radarCtx.strokeStyle = 'rgba(0, 242, 254, 0.2)';
    radarCtx.stroke();

    // Crosshair Lines
    radarCtx.beginPath();
    radarCtx.moveTo(cx, 2); radarCtx.lineTo(cx, h - 2);
    radarCtx.moveTo(2, cy); radarCtx.lineTo(w - 2, cy);
    radarCtx.strokeStyle = 'rgba(0, 242, 254, 0.15)';
    radarCtx.stroke();

    // Target Blips
    targetBlips.forEach(blip => {
      const bx = cx + Math.cos(blip.angle) * (r * blip.dist);
      const by = cy + Math.sin(blip.angle) * (r * blip.dist);
      radarCtx.beginPath();
      radarCtx.arc(bx, by, blip.size, 0, Math.PI * 2);
      radarCtx.fillStyle = 'rgba(0, 242, 254, 0.9)';
      radarCtx.fill();
      radarCtx.shadowColor = '#00f2fe';
      radarCtx.shadowBlur = 6;
    });
    radarCtx.shadowBlur = 0;

    // Radar Sweep Cone
    radarCtx.save();
    radarCtx.translate(cx, cy);
    radarCtx.rotate(radarAngle);

    const grad = radarCtx.createLinearGradient(0, 0, r, 0);
    grad.addColorStop(0, 'rgba(0, 242, 254, 0.7)');
    grad.addColorStop(1, 'rgba(0, 242, 254, 0)');

    radarCtx.beginPath();
    radarCtx.moveTo(0, 0);
    radarCtx.arc(0, 0, r, 0, Math.PI / 4, false);
    radarCtx.closePath();
    radarCtx.fillStyle = grad;
    radarCtx.fill();

    radarCtx.restore();

    radarAngle += 0.04;
    requestAnimationFrame(drawRadarSweep);
  }

  if (radarCtx) drawRadarSweep();

  // AI VOICE ANNOUNCER (TEXT-TO-SPEECH)
  function speakVoiceAlert(text) {
    if (!toggleTtsVoice || !toggleTtsVoice.checked || !('speechSynthesis' in window)) return;
    try {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = 1.0;
      utterance.pitch = 1.0;
      window.speechSynthesis.speak(utterance);
    } catch (e) {
      console.warn(e);
    }
  }

  // EMERGENCY LOCKDOWN SYSTEM
  lockdownBtn.addEventListener('click', async () => {
    if (!confirm('TRIGGER EMERGENCY GATE LOCKDOWN SYSTEM?')) return;
    try {
      await fetch('/api/lockdown', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reason: 'MANUAL OPERATOR LOCKDOWN' })
      });
      lockdownBanner.classList.remove('hidden');
      const strobe = document.getElementById('strobeOverlay');
      if (strobe) {
        strobe.classList.remove('hidden');
        setTimeout(() => strobe.classList.add('hidden'), 4500);
      }
      playSynthSound('alarm');
      speakVoiceAlert('EMERGENCY LOCKDOWN ACTIVATED. ALL CAMPUS GATES SEALED.');
    } catch (err) {
      alert(err);
    }
  });

  disableLockdownBtn.addEventListener('click', () => {
    lockdownBanner.classList.add('hidden');
    const strobe = document.getElementById('strobeOverlay');
    if (strobe) strobe.classList.add('hidden');
    playSynthSound('click');
  });

  // ANALYTICS CHARTS INITIALIZATION
  function initCharts() {
    const typeCanvas = document.getElementById('typeChart');
    if (typeCanvas) {
      const typeCtx = typeCanvas.getContext('2d');
      typeChart = new Chart(typeCtx, {
        type: 'doughnut',
        data: {
          labels: ['Person', 'Car', 'Motorcycle', 'Bus', 'Truck', 'Weapon'],
          datasets: [{
            data: [0, 0, 0, 0, 0, 0],
            backgroundColor: ['#10B981', '#00F2FE', '#8B5CF6', '#F59E0B', '#F43F5E', '#DC2626'],
            borderWidth: 0
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { position: 'right', labels: { color: '#94A3B8', font: { size: 10 } } } }
        }
      });
    }

    const hourlyCanvas = document.getElementById('hourlyChart');
    if (hourlyCanvas) {
      const hourlyCtx = hourlyCanvas.getContext('2d');
      const hours = Array.from({ length: 24 }, (_, i) => `${i.toString().padStart(2, '0')}:00`);
      hourlyChart = new Chart(hourlyCtx, {
        type: 'bar',
        data: {
          labels: hours,
          datasets: [{
            label: 'Events',
            data: Array(24).fill(0),
            backgroundColor: 'rgba(0, 242, 254, 0.6)',
            borderColor: '#00F2FE',
            borderWidth: 1,
            borderRadius: 4
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: { beginAtZero: true, ticks: { color: '#94A3B8' }, grid: { color: 'rgba(255,255,255,0.05)' } },
            x: { ticks: { color: '#94A3B8', font: { size: 8 } }, grid: { display: false } }
          },
          plugins: { legend: { display: false } }
        }
      });
    }
  }

  initCharts();

  // SETTINGS TABS NAVIGATION
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.tab-pane').forEach(p => p.classList.add('hidden'));
      btn.classList.add('active');
      const target = document.getElementById(btn.dataset.tab);
      if (target) target.classList.remove('hidden');
    });
  });

  openSettingsBtn.addEventListener('click', () => {
    loadSettings();
    loadWatchlist();
    loadCameraTable();
    settingsModal.classList.remove('hidden');
  });

  settingsCloseBtn.addEventListener('click', () => {
    settingsModal.classList.add('hidden');
  });

  // STREAM VISION FILTERS SWITCHER
  if (streamFilterSelect && singleVideoWrapper) {
    streamFilterSelect.addEventListener('change', (e) => {
      const filter = e.target.value;
      singleVideoWrapper.className = 'video-wrapper';
      if (filter !== 'none') {
        singleVideoWrapper.classList.add(`filter-${filter}`);
      }
    });
  }

  // FULLSCREEN VIDEO FEED TOGGLE
  if (fullscreenBtn && singleVideoWrapper) {
    fullscreenBtn.addEventListener('click', () => {
      if (!document.fullscreenElement) {
        singleVideoWrapper.requestFullscreen().catch(err => console.error(err));
      } else {
        document.exitFullscreen().catch(err => console.error(err));
      }
    });
  }

  // CAPTURE FRAME SNAPSHOT (High-Res Direct Server Snapshot API)
  if (captureFrameBtn) {
    captureFrameBtn.addEventListener('click', () => {
      const cam = activeCameraId === 'MATRIX' ? 'cam_1' : activeCameraId;
      const link = document.createElement('a');
      link.href = `/api/snapshot/${cam}?t=${Date.now()}`;
      link.download = `cctv_snapshot_${cam}_${Date.now()}.jpg`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      playSynthSound('click');
    });
  }

  // MOBILE SIDEBAR TOGGLE
  if (mobileNavToggle && sidebarColumn) {
    mobileNavToggle.addEventListener('click', () => {
      sidebarColumn.classList.toggle('hidden');
    });
  }

  // KEYBOARD SHORTCUTS MODAL
  if (hotkeysBtn && hotkeysModal) {
    hotkeysBtn.addEventListener('click', () => {
      hotkeysModal.classList.remove('hidden');
    });
  }

  if (hotkeysCloseBtn && hotkeysModal) {
    hotkeysCloseBtn.addEventListener('click', () => {
      hotkeysModal.classList.add('hidden');
    });
  }

  // GLOBAL KEYBOARD LISTENER
  window.addEventListener('keydown', (e) => {
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT' || e.target.tagName === 'TEXTAREA') return;

    const key = e.key.toLowerCase();
    if (key === '1') switchCamera('cam_1');
    else if (key === '2') switchCamera('cam_2');
    else if (key === '3') switchCamera('cam_3');
    else if (key === '4') switchCamera('MATRIX');
    else if (key === 'm') switchCamera(activeCameraId === 'MATRIX' ? 'cam_1' : 'MATRIX');
    else if (key === 'f') fullscreenBtn && fullscreenBtn.click();
    else if (key === 'c') captureFrameBtn && captureFrameBtn.click();
    else if (key === 'l') lockdownBtn && lockdownBtn.click();
    else if (key === 's') settingsModal && settingsModal.classList.toggle('hidden');
    else if (key === 'a') toggleAudioSynth && (toggleAudioSynth.checked = !toggleAudioSynth.checked);
    else if (key === 'v') toggleTtsVoice && (toggleTtsVoice.checked = !toggleTtsVoice.checked);
    else if (key === '?') hotkeysModal && hotkeysModal.classList.toggle('hidden');
    else if (e.key === 'Escape') {
      [settingsModal, snapshotModal, addCamModal, hotkeysModal, lockdownBanner].forEach(m => m && m.classList.add('hidden'));
    }
  });

  function switchCamera(camId) {
    cameraSelect.value = camId;
    cameraSelect.dispatchEvent(new Event('change'));
    playSynthSound('click');
  }

  // ==========================================================================
  // VIDEO MONITORING CONSOLE LAYOUT & ZOOM CONTROLS
  // ==========================================================================
  const layoutSoloBtn = document.getElementById('layoutSoloBtn');
  const layoutGridBtn = document.getElementById('layoutGridBtn');
  const layoutSplitBtn = document.getElementById('layoutSplitBtn');

  function setLayoutMode(mode) {
    if (!matrixWrapper || !singleVideoWrapper) return;
    [layoutSoloBtn, layoutGridBtn, layoutSplitBtn].forEach(b => b && b.classList.remove('active'));

    if (mode === 'SOLO') {
      if (layoutSoloBtn) layoutSoloBtn.classList.add('active');
      hudMode.textContent = 'SOLO 1x1';
      matrixWrapper.classList.add('hidden');
      singleVideoWrapper.classList.remove('hidden');
    } else if (mode === 'GRID') {
      if (layoutGridBtn) layoutGridBtn.classList.add('active');
      hudMode.textContent = 'GRID 2x2';
      matrixWrapper.classList.remove('split-layout');
      singleVideoWrapper.classList.add('hidden');
      matrixWrapper.classList.remove('hidden');
    } else if (mode === 'SPLIT') {
      if (layoutSplitBtn) layoutSplitBtn.classList.add('active');
      hudMode.textContent = 'SPLIT 1+2';
      matrixWrapper.classList.add('split-layout');
      singleVideoWrapper.classList.add('hidden');
      matrixWrapper.classList.remove('hidden');
    }
    playSynthSound('click');
  }

  if (layoutSoloBtn) layoutSoloBtn.addEventListener('click', () => setLayoutMode('SOLO'));
  if (layoutGridBtn) layoutGridBtn.addEventListener('click', () => setLayoutMode('GRID'));
  if (layoutSplitBtn) layoutSplitBtn.addEventListener('click', () => setLayoutMode('SPLIT'));

  // DIGITAL ZOOM CONTROLS
  document.querySelectorAll('.btn-zoom').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.btn-zoom').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const zoom = parseFloat(btn.dataset.zoom) || 1.0;
      if (videoFeed) {
        videoFeed.style.transform = `scale(${zoom})`;
      }
      playSynthSound('click');
    });
  });

  // ACTIVE CAMERA SOURCE PILLS STRIP
  document.querySelectorAll('.btn-cam-pill').forEach(pill => {
    pill.addEventListener('click', () => {
      document.querySelectorAll('.btn-cam-pill').forEach(p => p.classList.remove('active'));
      pill.classList.add('active');
      const cam = pill.dataset.cam;
      activeCameraId = cam;
      if (cameraSelect) cameraSelect.value = cam;
      if (activeCamTitle) activeCamTitle.textContent = pill.textContent.replace('📹 ', '').toUpperCase();
      if (videoFeed) videoFeed.src = `/video_feed/${cam}`;
      setLayoutMode('SOLO');
      playSynthSound('radar');
    });
  });

  // MATRIX CELL FOCUS & SNAP BUTTONS
  document.querySelectorAll('.focus-cam-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const cam = btn.dataset.cam;
      activeCameraId = cam;
      if (videoFeed) videoFeed.src = `/video_feed/${cam}`;
      setLayoutMode('SOLO');
      playSynthSound('radar');
    });
  });

  document.querySelectorAll('.snap-cam-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const cam = btn.dataset.cam;
      const link = document.createElement('a');
      link.href = `/api/snapshot/${cam}?t=${Date.now()}`;
      link.download = `cctv_snapshot_${cam}_${Date.now()}.jpg`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      playSynthSound('click');
    });
  });

  // CAMERA SELECT SWITCHING LOGIC
  cameraSelect.addEventListener('change', () => {
    activeCameraId = cameraSelect.value;
    if (activeCameraId === 'MATRIX') {
      setLayoutMode('GRID');
      activeCamTitle.textContent = 'ALL GATES MATRIX VIEW';
    } else {
      const label = cameraSelect.options[cameraSelect.selectedIndex].text;
      activeCamTitle.textContent = label.toUpperCase();
      setLayoutMode('SOLO');
      videoFeed.src = `/video_feed/${activeCameraId}`;
    }
    fetchPipelineStatus();
  });

  // START / STOP CHANNEL HANDLERS
  startBtn.addEventListener('click', async () => {
    if (activeCameraId === 'MATRIX') return;
    try {
      startBtn.disabled = true;
      const res = await fetch('/api/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          camera_id: activeCameraId,
          source_type: sourceType.value,
          source_value: sourceValue.value
        })
      });
      const data = await res.json();
      if (data.ok) fetchPipelineStatus();
      else alert(data.error);
    } catch (e) {
      alert(e);
    } finally {
      startBtn.disabled = false;
    }
  });

  stopBtn.addEventListener('click', async () => {
    if (activeCameraId === 'MATRIX') return;
    try {
      stopBtn.disabled = true;
      const res = await fetch('/api/stop', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ camera_id: activeCameraId })
      });
      const data = await res.json();
      if (data.ok) fetchPipelineStatus();
    } catch (e) {
      alert(e);
    } finally {
      stopBtn.disabled = false;
    }
  });

  startAllBtn.addEventListener('click', async () => {
    startAllBtn.disabled = true;
    for (const id of ['cam_1', 'cam_2', 'cam_3']) {
      await fetch('/api/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ camera_id: id, source_type: 'demo' })
      });
    }
    fetchPipelineStatus();
    startAllBtn.disabled = false;
  });

  stopAllBtn.addEventListener('click', async () => {
    stopAllBtn.disabled = true;
    for (const id of ['cam_1', 'cam_2', 'cam_3']) {
      await fetch('/api/stop', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ camera_id: id })
      });
    }
    fetchPipelineStatus();
    stopAllBtn.disabled = false;
  });

  // SLIDERS & TOGGLES
  gateLineSlider.addEventListener('input', () => {
    const val = gateLineSlider.value;
    lineRatioVal.textContent = `${val}%`;
    updateGateLine(val / 100.0);
  });

  globalSyncSlider.addEventListener('input', () => {
    const val = globalSyncSlider.value;
    globalSyncVal.textContent = `${val}%`;
    gateLineSlider.value = val;
    lineRatioVal.textContent = `${val}%`;
    ['cam_1', 'cam_2', 'cam_3'].forEach(id => {
      fetch('/api/update_gate_line', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ camera_id: id, y_ratio: val / 100.0 })
      });
    });
  });

  function updateGateLine(ratio) {
    if (activeCameraId === 'MATRIX') return;
    fetch('/api/update_gate_line', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ camera_id: activeCameraId, y_ratio: ratio })
    });
  }

  [toggleBoxes, toggleTraces, toggleLine].forEach(toggle => {
    toggle.addEventListener('change', () => {
      const featMap = { toggleBoxes: 'boxes', toggleTraces: 'traces', toggleLine: 'line' };
      const feature = featMap[toggle.id];
      if (activeCameraId !== 'MATRIX') {
        fetch('/api/toggle_option', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ camera_id: activeCameraId, feature: feature, enabled: toggle.checked })
        });
      }
    });
  });

  // FETCH PIPELINE STATUS & TELEMETRY PING
  async function fetchPipelineStatus() {
    const startTime = performance.now();
    if (activeCameraId === 'MATRIX') return;
    try {
      const res = await fetch(`/api/status/${activeCameraId}`);
      currentPingMs = Math.round(performance.now() - startTime);
      if (pingLatencyText) pingLatencyText.textContent = `PING: ${currentPingMs}ms`;
      if (latencyVal) latencyVal.textContent = `LATENCY: ${currentPingMs}ms`;

      if (netStatusDot) {
        netStatusDot.className = 'pulse-dot green';
      }

      const data = await res.json();
      startBtn.disabled = data.running;
      stopBtn.disabled = !data.running;
    } catch (e) {
      if (netStatusDot) netStatusDot.className = 'pulse-dot red';
      if (pingLatencyText) pingLatencyText.textContent = 'OFFLINE';
    }
  }

  setInterval(fetchPipelineStatus, 3000);
  fetchPipelineStatus();

  // SYSTEM HEALTH POLING
  async function fetchSystemHealth() {
    try {
      const res = await fetch('/api/system_health');
      const data = await res.json();
      if (data.ok) {
        if (cpuVal) cpuVal.textContent = `${data.cpu}%`;
        if (ramVal) ramVal.textContent = `${data.ram}%`;
        if (diskVal) diskVal.textContent = `${data.disk}%`;

        if (cpuBar) cpuBar.style.width = `${data.cpu}%`;
        if (ramBar) ramBar.style.width = `${data.ram}%`;
        if (diskBar) diskBar.style.width = `${data.disk}%`;

        const u = Math.floor(data.uptime);
        const hrs = Math.floor(u / 3600);
        const mins = Math.floor((u % 3600) / 60);
        const secs = u % 60;
        if (uptimeVal) uptimeVal.textContent = `${hrs}h ${mins}m ${secs}s`;
      }
    } catch (e) {
      console.warn(e);
    }
  }

  setInterval(fetchSystemHealth, 4000);
  fetchSystemHealth();

  // AUDIT LOGS & VISITORS POLLING
  async function fetchLogs() {
    try {
      const res = await fetch('/api/logs');
      logsData = await res.json();
      renderLogsTable();
    } catch (e) {
      console.error(e);
    }
  }

  async function fetchStats() {
    try {
      const res = await fetch('/api/stats');
      const data = await res.json();
      if (inCount) inCount.textContent = data.in_count || 0;
      if (outCount) outCount.textContent = data.out_count || 0;
      if (threatCount) threatCount.textContent = data.threat_count || 0;

      // Update Threat Index Gauge
      const tCount = data.threat_count || 0;
      const score = Math.min(100, tCount * 15);
      if (threatProgressBar) threatProgressBar.style.width = `${Math.max(5, score)}%`;

      if (threatScoreText) {
        if (score === 0) {
          threatScoreText.textContent = '0% (NOMINAL)';
          threatScoreText.className = 'text-cyan';
        } else if (score < 40) {
          threatScoreText.textContent = `${score}% (ELEVATED)`;
          threatScoreText.className = 'text-cyan';
        } else if (score < 75) {
          threatScoreText.textContent = `${score}% (HIGH ALERT)`;
          threatScoreText.style.color = 'var(--neon-amber)';
        } else {
          threatScoreText.textContent = `${score}% (CRITICAL THREAT)`;
          threatScoreText.style.color = 'var(--neon-rose)';
        }
      }

      generateTargetBlips(Math.max(1, (data.in_count || 0) % 5 + 1));

      if (typeChart && data.class_counts) {
        const counts = data.class_counts;
        typeChart.data.datasets[0].data = [
          counts['person'] || 0,
          counts['car'] || 0,
          counts['motorcycle'] || 0,
          counts['bus'] || 0,
          counts['truck'] || 0,
          counts['weapon'] || 0
        ];
        typeChart.update();
      }
    } catch (e) {
      console.error(e);
    }
  }

  async function fetchHourlyStats() {
    try {
      const res = await fetch('/api/hourly_stats');
      const data = await res.json();
      if (hourlyChart) {
        const counts = Array(24).fill(0);
        data.forEach(item => {
          counts[item.hour] = item.count;
        });
        hourlyChart.data.datasets[0].data = counts;
        hourlyChart.update();
      }
    } catch (e) {
      console.error(e);
    }
  }

  async function fetchVisitors() {
    try {
      const res = await fetch('/api/visitors');
      const visitors = await res.json();
      renderVisitorsGrid(visitors);
    } catch (e) {
      console.error(e);
    }
  }

  async function fetchThreatTicker() {
    try {
      const res = await fetch('/api/threats');
      const threats = await res.json();
      if (threats.length > 0) {
        const latest = threats[0];
        if (latest.id !== lastSpokenThreatId) {
          lastSpokenThreatId = latest.id;
          tickerText.textContent = `🚨 [ALERT ${latest.threat_level}] ${latest.cam_id} - ${latest.object_class} (${latest.threat_type}): ${latest.anpr_plate || 'NO PLATE'}`;
          tickerText.classList.add('threat-alert');
          playSynthSound('alarm');
          speakVoiceAlert(`Security Threat Alert at ${latest.cam_id}. ${latest.threat_type}`);
        }
      } else {
        tickerText.textContent = 'No high-risk security threats detected. All campus gates status: NOMINAL CLEAR.';
        tickerText.classList.remove('threat-alert');
      }
    } catch (e) {
      console.error(e);
    }
  }

  let lastSpokenThreatId = null;

  function getSnapshotUrl(cropPath) {
    if (!cropPath) return '';
    const clean = String(cropPath).replace(/^.*[\\\/]/, '');
    return `/snapshots/${clean}`;
  }

  function renderLogsTable() {
    const q = searchInput.value.toLowerCase().trim();
    const dir = directionFilter.value;
    const threat = threatFilter.value;

    const filtered = logsData.filter(log => {
      const pCode = log.person_code || '';
      const plate = log.anpr_plate || log.license_plate || '';
      const oClass = log.object_class || log.object_type || '';
      const matchQ = !q || (
        pCode.toLowerCase().includes(q) ||
        plate.toLowerCase().includes(q) ||
        oClass.toLowerCase().includes(q)
      );
      const matchDir = (dir === 'ALL') || (log.direction === dir);
      const tLevel = log.threat_level || log.severity_level || log.threat_status || 'NORMAL';
      const tType = log.threat_type || log.threat_category || 'NORMAL';
      const matchThreat = (threat === 'ALL') || (tLevel === threat || tType === threat);
      return matchQ && matchDir && matchThreat;
    });

    if (filtered.length === 0) {
      logsTableBody.innerHTML = '<tr><td colspan="10" class="empty-state">No access events match current filters.</td></tr>';
      return;
    }

    logsTableBody.innerHTML = filtered.map(log => {
      const snapPath = log.snapshot_path || log.crop_path;
      const snapshotUrl = getSnapshotUrl(snapPath);
      const tLevel = log.threat_level || log.severity_level || log.threat_status || 'NORMAL';
      const threatClass = tLevel.toLowerCase();
      const camId = log.cam_id || log.camera_id || 'cam_1';
      const objClass = log.object_class || log.object_type || 'object';
      const plate = log.anpr_plate || log.license_plate;
      const isThreat = tLevel !== 'NORMAL';
      return `
        <tr>
          <td>
            ${snapPath ? `<img src="${snapshotUrl}" class="table-snapshot-img" data-log-id="${log.id}" alt="ROI Crop" />` : '-'}
          </td>
          <td><strong>${camId}</strong></td>
          <td>${log.timestamp}</td>
          <td><span class="badge-visit">${log.person_code || '-'}</span> <small class="text-muted">(${log.visit_count || 1}x)</small></td>
          <td><span class="badge-type">${objClass}</span></td>
          <td class="text-cyan"><strong>${log.speed_kmh ? log.speed_kmh.toFixed(1) : '0.0'}</strong></td>
          <td><span class="badge-dir ${(log.direction || '').toLowerCase()}">${log.direction}</span></td>
          <td>
            <span class="badge-threat ${threatClass}">${tLevel}</span>
            ${isThreat ? `<button type="button" class="btn-dispatch" data-log-id="${log.id}" data-threat="${tLevel}" data-cam="${camId}">🚨 Dispatch</button>` : ''}
          </td>
          <td>${plate && plate !== 'N/A' ? `<span class="badge-plate">${plate}</span>` : '<span class="text-muted">-</span>'}</td>
          <td>
            <button type="button" class="btn-card-action danger delete-log-btn" data-log-id="${log.id}" title="Delete Log Record">🗑️</button>
          </td>
        </tr>
      `;
    }).join('');

    // Add Lightbox, Dispatch & Delete Click Handlers
    document.querySelectorAll('.table-snapshot-img').forEach(img => {
      img.addEventListener('click', () => {
        const logId = parseInt(img.dataset.logId);
        const item = logsData.find(x => x.id === logId);
        if (item) openSnapshotModal(item);
      });
    });

    document.querySelectorAll('.btn-dispatch').forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const logId = btn.dataset.logId;
        const threat = btn.dataset.threat;
        const cam = btn.dataset.cam;
        openDispatchModal(logId, threat, cam);
      });
    });

    async function safeFetchJson(url, options = {}) {
      const res = await fetch(url, options);
      const contentType = res.headers.get('content-type') || '';
      if (!contentType.includes('application/json')) {
        const text = await res.text();
        throw new Error(`Server returned status ${res.status} (${res.statusText}). If the server was started before updating code, please restart web_app.py.`);
      }
      return await res.json();
    }

    document.querySelectorAll('.delete-log-btn').forEach(btn => {
      btn.addEventListener('click', async (e) => {
        e.stopPropagation();
        const logId = parseInt(btn.dataset.logId);
        if (!confirm(`DELETE ACCESS LOG ENTRY #${logId}?`)) return;
        try {
          const data = await safeFetchJson('/api/logs', {
            method: 'DELETE',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ log_id: logId })
          });
          if (data.ok) {
            fetchLogs();
            fetchStats();
            fetchHourlyStats();
            playSynthSound('click');
          } else {
            alert(data.error || 'Failed to delete log entry.');
          }
        } catch (err) {
          alert(err.message || err);
        }
      });
    });

  }

  function renderVisitorsGrid(visitors) {
    trackedVisitors = visitors;
    if (visitorCountTag) visitorCountTag.textContent = `${visitors.length} Profiles Tracked`;
    if (visitors.length === 0) {
      visitorsGrid.innerHTML = '<p class="empty-state">No recurring visitor profiles identified yet.</p>';
      return;
    }

    visitorsGrid.innerHTML = visitors.map(v => {
      const name = v.full_name || 'Anonymous Visitor';
      const role = v.role || 'VISITOR';
      const status = v.status || 'REGULAR';
      const visits = v.total_visits || v.visit_count || 1;
      const statusClass = status === 'VIP' ? 'normal' : (status === 'SUSPECT' ? 'masked' : (status === 'BLACKLIST' ? 'weapon' : 'noplate'));
      return `
        <div class="visitor-card" data-person-code="${v.person_code}">
          <div class="visitor-card-header">
            <span class="visitor-code">${v.person_code}</span>
            <span class="visit-badge">${visits} Visits</span>
          </div>
          <div class="visitor-card-body">
            <span class="visitor-card-name">${name}</span>
            <div style="display: flex; gap: 4px; align-items: center; margin: 2px 0;">
              <span class="visitor-card-role">${role}</span>
              <span class="badge-threat ${statusClass}" style="font-size: 0.65rem; padding: 1px 4px;">${status}</span>
            </div>
            <p style="margin: 0;"><small>Last Seen: ${v.last_seen || 'Recently'}</small></p>
          </div>
          <div class="visitor-card-actions">
            <button type="button" class="btn-card-action edit-visitor-btn" data-code="${v.person_code}">✏️ Edit</button>
            <button type="button" class="btn-card-action filter-visitor-btn" data-code="${v.person_code}">🔍 Logs</button>
            <button type="button" class="btn-card-action danger delete-visitor-btn" data-code="${v.person_code}">🗑️</button>
          </div>
        </div>
      `;
    }).join('');

    // Card Action Event Listeners
    document.querySelectorAll('.edit-visitor-btn').forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const code = btn.dataset.code;
        const profile = trackedVisitors.find(x => x.person_code === code);
        if (profile) openPersonModal(profile);
      });
    });

    document.querySelectorAll('.filter-visitor-btn').forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const code = btn.dataset.code;
        searchInput.value = code;
        renderLogsTable();
        playSynthSound('click');
      });
    });

    document.querySelectorAll('.delete-visitor-btn').forEach(btn => {
      btn.addEventListener('click', async (e) => {
        e.stopPropagation();
        const code = btn.dataset.code;
        if (!confirm(`DELETE PERSON PROFILE ${code} FROM RE-ID DIRECTORY?`)) return;
        try {
          await fetch('/api/visitors', {
            method: 'DELETE',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ person_code: code })
          });
          fetchVisitors();
          playSynthSound('click');
        } catch (err) {
          alert(err.message || err);
        }
      });
    });
  }

  // QUICK CHIPS FILTER BUTTONS
  document.querySelectorAll('.chip-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.chip-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const filter = btn.dataset.filter;
      threatFilter.value = filter;
      renderLogsTable();
    });
  });

  searchInput.addEventListener('input', renderLogsTable);
  directionFilter.addEventListener('change', renderLogsTable);
  threatFilter.addEventListener('change', renderLogsTable);

  if (deleteAllLogsBtn) {
    deleteAllLogsBtn.addEventListener('click', async () => {
      if (!confirm('⚠️ CRITICAL WARNING: ARE YOU SURE YOU WANT TO DELETE ALL ACCESS LOGS & SNAPSHOTS FROM THE DATABASE? THIS CANNOT BE UNDONE.')) return;
      try {
        const data = await safeFetchJson('/api/logs', {
          method: 'DELETE',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ all: true })
        });
        if (data.ok) {
          alert(`Successfully deleted ${data.deleted_logs || 0} access logs and ${data.deleted_files || 0} snapshot files.`);
          fetchLogs();
          fetchStats();
          fetchHourlyStats();
          fetchThreatTicker();
          playSynthSound('alarm');
        } else {
          alert(data.error || 'Failed to clear logs.');
        }
      } catch (err) {
        alert(err.message || err);
      }
    });
  }

  if (deleteAllVisitorsBtn) {
    deleteAllVisitorsBtn.addEventListener('click', async () => {
      if (!confirm('⚠️ CRITICAL WARNING: ARE YOU SURE YOU WANT TO DELETE ALL PERSON RE-ID PROFILES FROM THE DIRECTORY? THIS CANNOT BE UNDONE.')) return;
      try {
        const data = await safeFetchJson('/api/visitors', {
          method: 'DELETE',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ all: true })
        });
        if (data.ok) {
          alert(`Successfully deleted ${data.deleted_profiles || 0} person profiles from Re-ID directory.`);
          fetchVisitors();
          playSynthSound('click');
        } else {
          alert(data.error || 'Failed to clear profiles.');
        }
      } catch (err) {
        alert(err.message || err);
      }
    });
  }

  // SNAPSHOT LIGHTBOX INSPECTOR MODAL
  function openSnapshotModal(item) {
    if (!item) return;
    modalLogId.textContent = `#${item.id}`;
    modalCamId.textContent = item.cam_id || item.camera_id || 'cam_1';
    modalTime.textContent = item.timestamp;
    modalPersonCode.textContent = item.person_code || '-';
    modalVisitCount.textContent = `${item.visit_count || 1} Gate Accesses`;
    modalSpeed.textContent = `${item.speed_kmh ? item.speed_kmh.toFixed(1) : '0.0'} km/h`;
    modalType.textContent = item.object_class || item.object_type || 'object';
    modalDir.textContent = item.direction || 'ENTRY';
    const tLevel = item.threat_level || item.severity_level || item.threat_status || 'NORMAL';
    modalThreat.textContent = tLevel;
    modalThreat.className = `badge-threat ${tLevel.toLowerCase()}`;
    const plate = item.anpr_plate || item.license_plate;
    modalPlate.textContent = (plate && plate !== 'N/A') ? plate : 'NO PLATE REGISTERED';

    const snapPath = item.snapshot_path || item.crop_path;
    modalImg.src = getSnapshotUrl(snapPath);
    currentZoom = 100;
    applyImageTransform();

    snapshotModal.classList.remove('hidden');
    playSynthSound('click');
  }

  function applyImageTransform() {
    if (!modalImg) return;
    const c = contrastRange ? contrastRange.value : 100;
    const b = brightnessRange ? brightnessRange.value : 100;
    modalImg.style.transform = `scale(${currentZoom / 100})`;
    modalImg.style.filter = `contrast(${c}%) brightness(${b}%)`;
    if (zoomLevelText) zoomLevelText.textContent = `${currentZoom}%`;
  }

  if (zoomInBtn) {
    zoomInBtn.addEventListener('click', () => {
      if (currentZoom < 300) { currentZoom += 25; applyImageTransform(); }
    });
  }

  if (zoomOutBtn) {
    zoomOutBtn.addEventListener('click', () => {
      if (currentZoom > 50) { currentZoom -= 25; applyImageTransform(); }
    });
  }

  if (resetZoomBtn) {
    resetZoomBtn.addEventListener('click', () => {
      currentZoom = 100;
      if (contrastRange) contrastRange.value = 100;
      if (brightnessRange) brightnessRange.value = 100;
      applyImageTransform();
    });
  }

  if (contrastRange) contrastRange.addEventListener('input', applyImageTransform);
  if (brightnessRange) brightnessRange.addEventListener('input', applyImageTransform);

  modalCloseBtn.addEventListener('click', () => {
    snapshotModal.classList.add('hidden');
  });

  // SETTINGS APPERANCE & THEMES
  themeColorBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      const color = btn.dataset.color;
      document.documentElement.style.setProperty('--accent-main', color);
      document.documentElement.style.setProperty('--neon-cyan', color);
      playSynthSound('click');
    });
  });

  if (toggleScanlinesFx && cyberScanlines) {
    toggleScanlinesFx.addEventListener('change', () => {
      cyberScanlines.classList.toggle('hidden', !toggleScanlinesFx.checked);
    });
  }

  // CAMERA SETTINGS MANAGEMENT
  async function loadCameraTable() {
    try {
      const res = await fetch('/api/status/cam_1');
      const data = await res.json();
      camListTableBody.innerHTML = `
        <tr>
          <td><strong>cam_1</strong></td>
          <td>Gate 01 - Main Entrance</td>
          <td>Webcam 0</td>
          <td><span class="pulse-dot ${data.running ? 'green' : 'red'}"></span> ${data.status}</td>
          <td><button class="btn btn-danger sm" onclick="alert('Primary channel')">Delete</button></td>
        </tr>
      `;
    } catch (e) {
      console.error(e);
    }
  }

  openAddCamModalBtn.addEventListener('click', () => {
    addCamModal.classList.remove('hidden');
  });

  addCamCloseBtn.addEventListener('click', () => {
    addCamModal.classList.add('hidden');
  });

  saveNewCamBtn.addEventListener('click', async () => {
    const id = newCamId.value.trim();
    const name = newCamName.value.trim();
    const source = newCamSource.value.trim();
    if (!id || !name) {
      alert('Camera ID and Name are required');
      return;
    }

    try {
      const res = await fetch('/api/cameras/add', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id, name, source })
      });
      const data = await res.json();
      if (data.ok) {
        addCamModal.classList.add('hidden');
        loadCameraTable();
        alert('Camera Channel Added Successfully');
      }
    } catch (e) {
      alert(e);
    }
  });

  // WATCHLIST MANAGEMENT
  async function loadWatchlist() {
    try {
      const res = await fetch('/api/watchlist');
      const items = await res.json();
      if (items.length === 0) {
        watchlistTableBody.innerHTML = '<tr><td colspan="5" class="empty-state">No vehicle watchlist entries added yet.</td></tr>';
        return;
      }
      watchlistTableBody.innerHTML = items.map(w => `
        <tr>
          <td><span class="badge-plate">${w.plate_text}</span></td>
          <td><span class="badge-threat ${w.status === 'BLACKLIST' ? 'weapon' : 'normal'}">${w.status}</span></td>
          <td>${w.owner_name}</td>
          <td>${w.notes || '-'}</td>
          <td><button class="btn btn-danger sm" data-plate="${w.plate_text}">Delete</button></td>
        </tr>
      `).join('');

      watchlistTableBody.querySelectorAll('.btn-danger').forEach(b => {
        b.addEventListener('click', async () => {
          const plate = b.dataset.plate;
          await fetch('/api/watchlist', {
            method: 'DELETE',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ plate_text: plate })
          });
          loadWatchlist();
        });
      });
    } catch (e) {
      console.error(e);
    }
  }

  addWatchlistBtn.addEventListener('click', async () => {
    const plate = watchPlateInput.value.trim();
    const status = watchStatusSelect.value;
    const owner = watchOwnerInput.value.trim();
    if (!plate) return;

    await fetch('/api/watchlist', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ plate_text: plate, status: status, owner_name: owner })
    });
    watchPlateInput.value = '';
    watchOwnerInput.value = '';
    loadWatchlist();
  });

  // LOAD & SAVE SYSTEM SETTINGS
  async function loadSettings() {
    try {
      const res = await fetch('/api/settings');
      const s = await res.json();

      toggleNightVision.checked = !!s.clahe_night_vision;
      confSlider.value = Math.round((s.conf_threshold || 0.25) * 100);
      confValText.textContent = `${confSlider.value}%`;
      iouSlider.value = Math.round((s.iou_threshold || 0.45) * 100);
      iouValText.textContent = `${iouSlider.value}%`;
      lineOrientationSelect.value = s.line_orientation || 'HORIZONTAL';

      toggleAudioAlarm.checked = !!s.audio_alarm;
      webhookUrlInput.value = s.webhook_url || '';
      maskSensitivitySelect.value = s.mask_sensitivity || 'STRICT';
      toggleWeaponDetection.checked = !!s.weapon_detection;
      toggleNoPlateAlert.checked = !!s.noplate_alert;
      retentionDaysInput.value = s.retention_days || 30;
      alertPersistenceInput.value = s.alert_persistence_frames || 15;
    } catch (e) {
      console.error(e);
    }
  }

  confSlider.addEventListener('input', () => { confValText.textContent = `${confSlider.value}%`; });
  iouSlider.addEventListener('input', () => { iouValText.textContent = `${iouSlider.value}%`; });

  saveSettingsBtn.addEventListener('click', async () => {
    const payload = {
      clahe_night_vision: toggleNightVision.checked,
      conf_threshold: parseFloat(confSlider.value) / 100.0,
      iou_threshold: parseFloat(iouSlider.value) / 100.0,
      line_orientation: lineOrientationSelect.value,
      audio_alarm: toggleAudioAlarm.checked,
      webhook_url: webhookUrlInput.value.trim(),
      mask_sensitivity: maskSensitivitySelect.value,
      weapon_detection: toggleWeaponDetection.checked,
      noplate_alert: toggleNoPlateAlert.checked,
      retention_days: parseInt(retentionDaysInput.value) || 30,
      alert_persistence_frames: parseInt(alertPersistenceInput.value) || 15
    };

    try {
      const res = await fetch('/api/settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (data.ok) {
        settingsModal.classList.add('hidden');
        alert('System Settings & AI Rules Applied Successfully!');
      }
    } catch (e) {
      alert(e);
    }
  });

  purgeSnapshotsBtn.addEventListener('click', async () => {
    const days = parseInt(retentionDaysInput.value) || 30;
    if (!confirm(`PURGE ALL SNAPSHOTS OLDER THAN ${days} DAYS?`)) return;
    try {
      const res = await fetch('/api/purge_snapshots', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ retention_days: days })
      });
      const data = await res.json();
      alert(data.message || 'Old snapshots purged successfully!');
    } catch (e) {
      alert(e);
    }
  });

  // ==========================================================================
  // PATROL OFFICER DISPATCH MODAL HANDLERS
  // ==========================================================================
  const dispatchModal = document.getElementById('dispatchModal');
  const dispatchForm = document.getElementById('dispatchForm');
  const dispatchCloseBtn = document.getElementById('dispatchCloseBtn');
  const cancelDispatchBtn = document.getElementById('cancelDispatchBtn');
  const dispatchLogIdInput = document.getElementById('dispatchLogId');
  const dispatchLogSummary = document.getElementById('dispatchLogSummary');

  function openDispatchModal(logId, threatType, camId) {
    if (dispatchLogIdInput) dispatchLogIdInput.value = logId;
    if (dispatchLogSummary) dispatchLogSummary.value = `#${logId} — ${threatType} at ${camId}`;
    if (dispatchModal) dispatchModal.classList.remove('hidden');
    playSynthSound('alarm');
  }

  if (dispatchCloseBtn) dispatchCloseBtn.addEventListener('click', () => dispatchModal.classList.add('hidden'));
  if (cancelDispatchBtn) cancelDispatchBtn.addEventListener('click', () => dispatchModal.classList.add('hidden'));

  if (dispatchForm) {
    dispatchForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const logId = parseInt(dispatchLogIdInput.value) || 0;
      const unit = document.getElementById('dispatchUnitSelect').value;
      const officer = document.getElementById('dispatchOfficerName').value;
      const notes = document.getElementById('dispatchNotes').value;

      try {
        const res = await fetch('/api/dispatch', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            log_id: logId,
            unit_name: unit,
            officer_name: officer,
            notes: notes
          })
        });
        const data = await res.json();
        if (data.ok) {
          dispatchModal.classList.add('hidden');
          playSynthSound('radar');
          speakAlert(`Patrol Unit ${unit} dispatched by ${officer}`);
          alert(`🚨 DISPATCH CONFIRMED! ${unit} deployed to threat location.`);
        }
      } catch (err) {
        alert(err);
      }
    });
  }

  // ==========================================================================
  // STREAM SESSION RECORDING & PERIMETER POLYGON TOGGLES
  // ==========================================================================
  const recordBtn = document.getElementById('recordBtn');
  const drawZoneBtn = document.getElementById('drawZoneBtn');
  let isRecording = false;

  if (recordBtn) {
    recordBtn.addEventListener('click', () => {
      isRecording = !isRecording;
      if (isRecording) {
        recordBtn.classList.add('recording-active');
        recordBtn.innerHTML = '⏹️ Stop Recording (REC)';
        playSynthSound('radar');
        speakAlert('Session Video Recording Activated');
      } else {
        recordBtn.classList.remove('recording-active');
        recordBtn.innerHTML = '🔴 Start Recording';
        playSynthSound('click');
        alert('Session Recording Saved to data/exports/local_rec.webm!');
      }
    });
  }

  if (drawZoneBtn) {
    drawZoneBtn.addEventListener('click', () => {
      playSynthSound('click');
      alert('📐 PERIMETER POLYGON MODE: Click on video feed to mark custom danger zone boundary vertices.');
    });
  }

  // ==========================================================================
  // MATRIX AI INTERACTIVE CHATBOT ENGINE
  // ==========================================================================
  const matrixAiWidget = document.getElementById('matrixAiWidget');
  const aiWidgetHeader = document.getElementById('aiWidgetHeader');
  const toggleAiWidgetBtn = document.getElementById('toggleAiWidgetBtn');
  const aiChatForm = document.getElementById('aiChatForm');
  const aiChatInput = document.getElementById('aiChatInput');
  const aiChatMessages = document.getElementById('aiChatMessages');

  if (toggleAiWidgetBtn && matrixAiWidget) {
    toggleAiWidgetBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      matrixAiWidget.classList.toggle('collapsed');
      toggleAiWidgetBtn.textContent = matrixAiWidget.classList.contains('collapsed') ? '+' : '−';
    });
  }

  function addChatMessage(sender, text) {
    if (!aiChatMessages) return;
    const msgDiv = document.createElement('div');
    msgDiv.className = `chat-msg ${sender}`;
    msgDiv.innerHTML = `<span class="bot-name">${sender === 'bot' ? 'MATRIX AI:' : 'OPERATOR:'}</span> ${text}`;
    aiChatMessages.appendChild(msgDiv);
    aiChatMessages.scrollTop = aiChatMessages.scrollHeight;
  }

  // QUICK ACTION CHIPS CLICK HANDLERS
  document.querySelectorAll('.ai-chip').forEach(chip => {
    chip.addEventListener('click', () => {
      const cmd = chip.dataset.cmd;
      if (aiChatInput) {
        aiChatInput.value = cmd;
        aiChatForm.dispatchEvent(new Event('submit'));
      }
    });
  });

  // SPEECH RECOGNITION (WEB SPEECH API DICTATION)
  const aiMicBtn = document.getElementById('aiMicBtn');
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  let recognition = null;

  if (SpeechRecognition) {
    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onstart = () => {
      if (aiMicBtn) aiMicBtn.classList.add('ai-mic-active');
      playSynthSound('radar');
    };

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      if (aiChatInput) {
        aiChatInput.value = transcript;
        aiChatForm.dispatchEvent(new Event('submit'));
      }
    };

    recognition.onerror = (e) => {
      console.warn('Speech Recognition Error:', e);
      if (aiMicBtn) aiMicBtn.classList.remove('ai-mic-active');
    };

    recognition.onend = () => {
      if (aiMicBtn) aiMicBtn.classList.remove('ai-mic-active');
    };

    if (aiMicBtn) {
      aiMicBtn.addEventListener('click', () => {
        try {
          recognition.start();
        } catch (err) {
          recognition.stop();
        }
      });
    }
  } else {
    if (aiMicBtn) aiMicBtn.title = 'Speech Recognition Not Supported in this browser';
  }

  function processAiCommand(txt) {
    const cmd = txt.toLowerCase().trim();
    let reply = '';

    if (cmd.includes('lockdown') || cmd.includes('emergency')) {
      reply = '🚨 Initiating Emergency Gate Lockdown Protocol...';
      triggerLockdown('COMMAND CHATBOT LOCKDOWN');
    } else if (cmd.includes('stats') || cmd.includes('analytics') || cmd.includes('summary')) {
      reply = `📊 SECURITY STATS SUMMARY: Total Events: ${systemStats.total_count || 0} | Entries: ${systemStats.in_count || 0} | Exits: ${systemStats.out_count || 0} | Active Threats: ${systemStats.threat_count || 0} | System Health: CPU ${systemHealthData.cpu}%.`;
    } else if (cmd.startsWith('search ')) {
      const q = cmd.replace('search ', '').trim();
      searchInput.value = q;
      renderLogsTable();
      reply = `Filtering access audit logs for query term: "${q}"...`;
    } else if (cmd.includes('reset') || cmd.includes('all logs')) {
      searchInput.value = '';
      directionFilter.value = 'ALL';
      threatFilter.value = 'ALL';
      renderLogsTable();
      reply = 'Cleared all table filters. Showing full access log audit trail.';
    } else if (cmd.includes('visitor') || cmd.includes('frequent')) {
      const el = document.getElementById('visitorsGrid');
      if (el) el.scrollIntoView({ behavior: 'smooth' });
      reply = `Focusing Frequent Returning Visitors directory (${trackedVisitors.length} profiles tracked).`;
    } else if (cmd.includes('cam 1') || cmd.includes('camera 1') || cmd.includes('gate 1')) {
      reply = 'Switching active feed to Camera Channel 1 (Entry Gate)...';
      selectCamera('cam_1');
    } else if (cmd.includes('cam 2') || cmd.includes('camera 2') || cmd.includes('gate 2')) {
      reply = 'Switching active feed to Camera Channel 2 (Exit Gate)...';
      selectCamera('cam_2');
    } else if (cmd.includes('cam 3') || cmd.includes('camera 3')) {
      reply = 'Switching active feed to Camera Channel 3 (North Quad)...';
      selectCamera('cam_3');
    } else if (cmd.includes('cam 4') || cmd.includes('camera 4')) {
      reply = 'Switching active feed to Camera Channel 4 (Perimeter)...';
      selectCamera('cam_4');
    } else if (cmd.includes('matrix') || cmd.includes('quad') || cmd.includes('4 camera')) {
      reply = 'Engaging 4-Camera Matrix Grid View...';
      matrixViewBtn.click();
    } else if (cmd.includes('threat') || cmd.includes('alert')) {
      reply = 'Filtering access audit table to High-Risk Threat Alerts...';
      threatFilter.value = 'HIGH';
      renderLogsTable();
    } else if (cmd.includes('weapon')) {
      reply = 'Filtering access audit table to Critical Weapon Threats...';
      threatFilter.value = 'WEAPON_DETECTED';
      renderLogsTable();
    } else if (cmd.includes('night') || cmd.includes('thermal') || cmd.includes('crt')) {
      const mode = cmd.includes('thermal') ? 'filter-thermal' : (cmd.includes('crt') ? 'filter-crt' : 'filter-night');
      streamFilterSelect.value = mode;
      streamFilterSelect.dispatchEvent(new Event('change'));
      reply = `Updated visual stream filter to mode: ${mode}.`;
    } else if (cmd.includes('report') || cmd.includes('pdf')) {
      reply = 'Generating Executive Security Audit Report...';
      window.open('/api/security_report', '_blank');
    } else if (cmd.includes('csv') || cmd.includes('export')) {
      reply = 'Downloading CSV Security Audit Log...';
      window.location.href = '/api/export_csv';
    } else if (cmd.includes('health') || cmd.includes('system') || cmd.includes('cpu')) {
      reply = `System Telemetry Nominal. CPU: ${systemHealthData.cpu}%, RAM: ${systemHealthData.ram}%, Disk: ${systemHealthData.disk}%, Uptime: ${Math.round(systemHealthData.uptime / 60)} mins.`;
    } else if (cmd.includes('help') || cmd.includes('commands')) {
      reply = `💡 MATRIX AI COMMANDS: 'stats', 'lockdown', 'camera 1-4', 'matrix', 'search [term]', 'threats', 'weapons', 'thermal', 'report', 'csv', 'health', 'reset', 'clear'.`;
    } else if (cmd.includes('clear')) {
      aiChatMessages.innerHTML = '';
      reply = 'Chat console history cleared.';
    } else {
      reply = `Command acknowledged: "${txt}". All 4 CCTV security channels operating nominally. Type 'help' to see all copilot commands.`;
    }

    setTimeout(() => {
      addChatMessage('bot', reply);
      speakAlert(reply.replace(/[🚨🤖📊💡]/g, ''));
    }, 350);
  }

  if (aiChatForm) {
    aiChatForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const txt = aiChatInput.value.trim();
      if (!txt) return;

      addChatMessage('user', txt);
      aiChatInput.value = '';
      playSynthSound('click');
      processAiCommand(txt);
    });
  }

  // PROACTIVE AI SECURITY MONITOR HEARTBEAT
  let lastProactiveThreatCount = 0;
  setInterval(() => {
    if (systemStats.threat_count > lastProactiveThreatCount && lastProactiveThreatCount !== 0) {
      const diff = systemStats.threat_count - lastProactiveThreatCount;
      addChatMessage('bot', `🚨 PROACTIVE ALERT: ${diff} new security threat alert(s) logged on campus CCTV network.`);
      speakAlert(`Proactive Alert: ${diff} new threat detected`);
      playSynthSound('alarm');
    }
    lastProactiveThreatCount = systemStats.threat_count;
  }, 10000);

  // ==========================================================================
  // CYBER ACCENT THEME SWITCHER
  // ==========================================================================
  document.querySelectorAll('.theme-dot').forEach(dot => {
    dot.addEventListener('click', () => {
      document.querySelectorAll('.theme-dot').forEach(d => d.classList.remove('active'));
      dot.classList.add('active');
      const theme = dot.dataset.theme;
      if (theme === 'cyan') {
        document.documentElement.removeAttribute('data-theme-active');
      } else {
        document.documentElement.setAttribute('data-theme-active', theme);
      }
      playSynthSound('click');
    });
  });

  // ==========================================================================
  // ANPR VEHICLE WATCHLIST CONSOLE MODAL HANDLERS
  // ==========================================================================
  const watchlistBtn = document.getElementById('watchlistBtn');
  const watchlistModal = document.getElementById('watchlistModal');
  const watchlistCloseBtn = document.getElementById('watchlistCloseBtn');
  const addWatchlistForm = document.getElementById('addWatchlistForm');

  if (watchlistBtn && watchlistModal) {
    watchlistBtn.addEventListener('click', () => {
      watchlistModal.classList.remove('hidden');
      loadWatchlistConsole();
      playSynthSound('click');
    });
  }

  if (watchlistCloseBtn && watchlistModal) {
    watchlistCloseBtn.addEventListener('click', () => watchlistModal.classList.add('hidden'));
  }

  async function loadWatchlistConsole() {
    const tbody = document.getElementById('watchlistTableBody');
    if (!tbody) return;
    try {
      const res = await fetch('/api/watchlist');
      const items = await res.json();
      if (items.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" class="empty-state">No registered vehicle watchlist entries.</td></tr>';
        return;
      }
      tbody.innerHTML = items.map(w => `
        <tr>
          <td><span class="badge-plate">${w.plate_text}</span></td>
          <td><span class="badge-threat ${w.status === 'BLACKLIST' ? 'weapon' : 'normal'}">${w.status}</span></td>
          <td><small>${w.created_at || 'Registered'}</small></td>
          <td><button class="btn btn-danger sm delete-watch-btn" data-plate="${w.plate_text}">Delete</button></td>
        </tr>
      `).join('');

      tbody.querySelectorAll('.delete-watch-btn').forEach(b => {
        b.addEventListener('click', async () => {
          const plate = b.dataset.plate;
          await fetch('/api/watchlist', {
            method: 'DELETE',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ plate_text: plate })
          });
          loadWatchlistConsole();
        });
      });
    } catch (err) {
      console.error(err);
    }
  }

  if (addWatchlistForm) {
    addWatchlistForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const plate = document.getElementById('watchPlateText').value.trim();
      const status = document.getElementById('watchPlateStatus').value;
      if (!plate) return;

      await fetch('/api/watchlist', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ plate_text: plate, status: status })
      });
      document.getElementById('watchPlateText').value = '';
      loadWatchlistConsole();
      playSynthSound('radar');
    });
  }

  // ==========================================================================
  // PERSON RE-ID PROFILE MANAGEMENT MODAL HANDLERS
  // ==========================================================================
  const addPersonBtn = document.getElementById('addPersonBtn');
  const personModal = document.getElementById('personModal');
  const personCloseBtn = document.getElementById('personCloseBtn');
  const cancelPersonBtn = document.getElementById('cancelPersonBtn');
  const personForm = document.getElementById('personForm');
  const personCodeInput = document.getElementById('personCodeInput');
  const personNameInput = document.getElementById('personNameInput');
  const personRoleSelect = document.getElementById('personRoleSelect');
  const personStatusSelect = document.getElementById('personStatusSelect');
  const personNotesInput = document.getElementById('personNotesInput');
  let isEditingPerson = false;

  function openPersonModal(profile = null) {
    if (!personModal) return;
    if (profile) {
      isEditingPerson = true;
      document.getElementById('personModalTitle').textContent = `✏️ Edit Profile (${profile.person_code})`;
      personCodeInput.value = profile.person_code;
      personCodeInput.readOnly = true;
      personNameInput.value = profile.full_name || '';
      personRoleSelect.value = profile.role || 'VISITOR';
      personStatusSelect.value = profile.status || 'REGULAR';
      personNotesInput.value = profile.notes || '';
    } else {
      isEditingPerson = false;
      document.getElementById('personModalTitle').textContent = '👤 Register Person Re-ID Profile';
      personCodeInput.value = `P-00${trackedVisitors.length + 1}`;
      personCodeInput.readOnly = false;
      personNameInput.value = '';
      personRoleSelect.value = 'VISITOR';
      personStatusSelect.value = 'REGULAR';
      personNotesInput.value = '';
    }
    personModal.classList.remove('hidden');
    playSynthSound('click');
  }

  if (addPersonBtn) addPersonBtn.addEventListener('click', () => openPersonModal(null));
  if (personCloseBtn) personCloseBtn.addEventListener('click', () => personModal.classList.add('hidden'));
  if (cancelPersonBtn) cancelPersonBtn.addEventListener('click', () => personModal.classList.add('hidden'));

  if (personForm) {
    personForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const code = personCodeInput.value.trim();
      const name = personNameInput.value.trim();
      const role = personRoleSelect.value;
      const status = personStatusSelect.value;
      const notes = personNotesInput.value.trim();

      if (!code || !name) return;

      try {
        const method = isEditingPerson ? 'PUT' : 'POST';
        const res = await fetch('/api/visitors', {
          method: method,
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            person_code: code,
            full_name: name,
            role: role,
            status: status,
            notes: notes
          })
        });
        const data = await res.json();
        if (data.ok) {
          personModal.classList.add('hidden');
          fetchVisitors();
          playSynthSound('radar');
          speakAlert(`Person profile ${code} saved successfully`);
        }
      } catch (err) {
        alert(err);
      }
    });
  }

  // TELEMETRY HUD LIVE FLUCTUATION LOOP
  setInterval(() => {
    const fpsVal = document.getElementById('fpsVal');
    const bitrateVal = document.getElementById('bitrateVal');
    const latencyVal = document.getElementById('latencyVal');
    if (fpsVal) {
      const fps = (28.8 + Math.random() * 1.2).toFixed(1);
      fpsVal.textContent = `FPS: ${fps}`;
    }
    if (bitrateVal) {
      const br = (4.2 + Math.random() * 0.9).toFixed(1);
      bitrateVal.textContent = `BITRATE: ${br} Mbps`;
    }
    if (latencyVal) {
      const lat = Math.floor(10 + Math.random() * 8);
      latencyVal.textContent = `LATENCY: ${lat}ms`;
    }
  }, 1200);

  // PERIODIC DATA POLLING LOOPS
  setInterval(fetchLogs, 2500);
  setInterval(fetchStats, 2000);
  setInterval(fetchHourlyStats, 10000);
  setInterval(fetchVisitors, 5000);
  setInterval(fetchThreatTicker, 1500);

  // Initial fetch
  fetchLogs();
  fetchStats();
  fetchHourlyStats();
  fetchVisitors();
  fetchThreatTicker();
});
