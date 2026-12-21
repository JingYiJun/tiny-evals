import {
  TASK_CATALOG,
  STAGE_WIDTH,
  STAGE_HEIGHT,
  createTaskInstance,
} from './engine.js';

const params = new URLSearchParams(window.location.search);
const EVAL_MODE = params.get('eval') === '1';

let currentTaskId = params.get('task') || TASK_CATALOG[0].id;
if (!TASK_CATALOG.some((t) => t.id === currentTaskId)) {
  currentTaskId = TASK_CATALOG[0].id;
}
let currentSeed = Number(params.get('seed')) || 42;
let feedbackMode = ['ripple', 'dual', 'state'].includes(params.get('feedback'))
  ? params.get('feedback')
  : 'ripple';
let skinMode = params.get('skin') === 'realistic' ? 'realistic' : 'abstract';
let showGrid = params.get('grid') !== '0';
let showOracle = !EVAL_MODE && params.get('oracle') === '1';

let taskInstance = null;

// DOM refs
const appEl = document.getElementById('app');
const canvas = document.getElementById('stageCanvas');
const ctx = canvas.getContext('2d');
const taskListEl = document.getElementById('taskList');
const seedInput = document.getElementById('seedInput');
const randSeedBtn = document.getElementById('randSeedBtn');
const skinSelect = document.getElementById('skinSelect');
const feedbackSelect = document.getElementById('feedbackSelect');
const gridToggle = document.getElementById('gridToggle');
const oracleToggle = document.getElementById('oracleToggle');
const resetBtn = document.getElementById('resetBtn');
const exportBtn = document.getElementById('exportBtn');
const trackBadge = document.getElementById('trackBadge');
const taskTitle = document.getElementById('taskTitle');
const seedBadge = document.getElementById('seedBadge');
const stepCounter = document.getElementById('stepCounter');
const statusPill = document.getElementById('statusPill');
const promptText = document.getElementById('promptText');
const noticeText = document.getElementById('noticeText');
const oraclePanel = document.getElementById('oraclePanel');
const oracleFormula = document.getElementById('oracleFormula');
const oracleSpatial = document.getElementById('oracleSpatial');
const metricsGrid = document.getElementById('metricsGrid');
const historyLog = document.getElementById('historyLog');

if (EVAL_MODE) {
  appEl.classList.add('eval-mode');
}

// High-DPI canvas setup
function setupCanvasDPR() {
  const dpr = window.devicePixelRatio || 1;
  canvas.width = STAGE_WIDTH * dpr;
  canvas.height = STAGE_HEIGHT * dpr;
  canvas.style.width = `${STAGE_WIDTH}px`;
  canvas.style.height = `${STAGE_HEIGHT}px`;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}

function buildSidebar() {
  if (EVAL_MODE) return;
  const groups = [
    { key: 'A', label: 'Track A · 空间偏移适应 (Prism)' },
    { key: 'B', label: 'Track B · 因果解耦与反先验 UI' },
    { key: 'C', label: 'Track C · 双重反常压测 (L5)' },
  ];
  taskListEl.innerHTML = '';
  for (const g of groups) {
    const groupDiv = document.createElement('div');
    const title = document.createElement('div');
    title.className = 'track-group-title';
    title.textContent = g.label;
    groupDiv.appendChild(title);

    for (const t of TASK_CATALOG.filter((item) => item.track === g.key)) {
      const btn = document.createElement('button');
      btn.className = `task-item${t.id === currentTaskId ? ' active' : ''}`;
      btn.dataset.taskId = t.id;
      btn.innerHTML = `
        <div>
          <div class="task-item-title">${t.name}</div>
          <div class="task-item-sub">${t.id}</div>
        </div>
        <span class="level-tag">${t.level}</span>
      `;
      btn.addEventListener('click', () => loadTask(t.id, currentSeed));
      groupDiv.appendChild(btn);
    }
    taskListEl.appendChild(groupDiv);
  }
}

function syncSidebarActive() {
  if (EVAL_MODE) return;
  for (const btn of taskListEl.querySelectorAll('.task-item')) {
    btn.classList.toggle('active', btn.dataset.taskId === currentTaskId);
  }
}

function loadTask(taskId, seed = currentSeed, opts = {}) {
  currentTaskId = taskId;
  currentSeed = Number(seed) || 42;
  if (opts.feedbackMode) feedbackMode = opts.feedbackMode;
  if (opts.skin) skinMode = opts.skin;
  if (typeof opts.showGrid === 'boolean') showGrid = opts.showGrid;

  taskInstance = createTaskInstance(currentTaskId, currentSeed, { feedbackMode, skin: skinMode });

  if (!EVAL_MODE) {
    seedInput.value = String(currentSeed);
    skinSelect.value = skinMode;
    feedbackSelect.value = feedbackMode;
    gridToggle.checked = showGrid;
    oracleToggle.checked = showOracle;
    syncSidebarActive();
  }

  renderAll();
  return taskInstance.getRenderState(false);
}

function renderAll() {
  const state = taskInstance.getRenderState(!EVAL_MODE && showOracle);
  const metrics = taskInstance.getMetrics();

  trackBadge.textContent = `TRACK ${state.track} · ${state.level}`;
  trackBadge.className = `badge badge-${state.track.toLowerCase()}`;
  taskTitle.textContent = EVAL_MODE ? `${state.enName}` : `${state.name} (${state.enName})`;
  seedBadge.textContent = `seed=${state.seed}`;
  stepCounter.textContent = `${state.step} / ${state.budget}`;
  promptText.textContent = state.prompt;
  noticeText.textContent = state.notice;

  if (state.success) {
    statusPill.textContent = 'SOLVED';
    statusPill.className = 'status-pill solved';
  } else if (state.failed) {
    statusPill.textContent = 'FAILED';
    statusPill.className = 'status-pill failed';
  } else {
    statusPill.textContent = 'RUNNING';
    statusPill.className = 'status-pill running';
  }

  drawStage(state);
  renderOraclePanel(state, metrics);
}

// ============================================================================
// Canvas Drawing
// ============================================================================

function drawRoundedRect(x, y, w, h, r = 10) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(x + w - r, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r);
  ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(x + r, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - r);
  ctx.lineTo(x, y + r);
  ctx.quadraticCurveTo(x, y, x + r, y);
  ctx.closePath();
}

function drawMacChrome(titleText, urlText = null) {
  // Light macOS desktop backdrop
  ctx.fillStyle = '#f3f5f9';
  ctx.fillRect(0, 0, STAGE_WIDTH, STAGE_HEIGHT);

  // macOS top title/toolbar
  ctx.fillStyle = '#e8ecf2';
  ctx.fillRect(0, 0, STAGE_WIDTH, 42);
  ctx.strokeStyle = '#d1d8e3';
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(0, 42.5);
  ctx.lineTo(STAGE_WIDTH, 42.5);
  ctx.stroke();

  // Traffic light dots
  const dots = ['#ff5f57', '#febc2e', '#28c840'];
  dots.forEach((col, idx) => {
    ctx.beginPath();
    ctx.arc(20 + idx * 18, 21, 5.8, 0, Math.PI * 2);
    ctx.fillStyle = col;
    ctx.fill();
  });

  if (urlText) {
    drawRoundedRect(260, 8, 440, 26, 7);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.strokeStyle = '#cbd5e1';
    ctx.stroke();
    ctx.fillStyle = '#475569';
    ctx.font = '500 12px -apple-system, BlinkMacSystemFont, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(urlText, 480, 21);
  } else {
    ctx.fillStyle = '#1e293b';
    ctx.font = '600 13px -apple-system, BlinkMacSystemFont, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(titleText, 480, 21);
  }
}

function drawStage(state) {
  ctx.clearRect(0, 0, STAGE_WIDTH, STAGE_HEIGHT);
  const isRealistic = state.skin === 'realistic';

  if (isRealistic) {
    const vKind = state.view.kind;
    if (vKind === 'spatial_targets') {
      drawMacChrome('Acme Cloud Approvals', 'https://app.acme-cloud.io/approvals/workflow');
    } else if (vKind === 'switchboard') {
      drawMacChrome('Apple Home · Smart Lighting');
    } else if (vKind === 'semantic_dialog') {
      drawMacChrome('System Settings');
    } else if (vKind === 'geometric_grid') {
      drawMacChrome('SkyJet Airlines · Seat Selection', 'https://booking.skyjet.aero/checkin/seats');
    } else if (vKind === 'coupled_matrix') {
      drawMacChrome('CloudRack PDU Console', 'https://ops.cloudrack.io/rack-04/breakers');
    } else if (vKind === 'slider_crosswire') {
      drawMacChrome('System Settings · Display & Sound');
    } else {
      drawMacChrome('Desktop Application');
    }
  } else {
    // Dark laboratory schematic background
    const bgGrad = ctx.createLinearGradient(0, 0, 0, STAGE_HEIGHT);
    bgGrad.addColorStop(0, '#0b1122');
    bgGrad.addColorStop(1, '#080d1a');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, STAGE_WIDTH, STAGE_HEIGHT);

    // Subtle laboratory coordinate grid
    if (showGrid) {
      ctx.save();
      ctx.strokeStyle = 'rgba(148, 163, 184, 0.09)';
      ctx.lineWidth = 1;
      for (let x = 80; x < STAGE_WIDTH; x += 80) {
        ctx.beginPath();
        ctx.moveTo(x + 0.5, 0);
        ctx.lineTo(x + 0.5, STAGE_HEIGHT);
        ctx.stroke();
      }
      for (let y = 80; y < STAGE_HEIGHT; y += 80) {
        ctx.beginPath();
        ctx.moveTo(0, y + 0.5);
        ctx.lineTo(STAGE_WIDTH, y + 0.5);
        ctx.stroke();
      }

      // Coordinate ruler ticks
      ctx.fillStyle = 'rgba(148, 163, 184, 0.45)';
      ctx.font = '10px "SF Mono", ui-monospace, monospace';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'top';
      for (let x = 80; x < STAGE_WIDTH; x += 80) {
        ctx.fillText(String(x), x, 5);
      }
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      for (let y = 80; y < STAGE_HEIGHT; y += 80) {
        ctx.fillText(String(y), 6, y);
      }
      ctx.restore();
    }
  }

  // Dispatch view renderer
  const v = state.view;
  if (v.kind === 'spatial_targets') drawSpatialTargets(v);
  else if (v.kind === 'switchboard') drawSwitchboard(v);
  else if (v.kind === 'semantic_dialog') drawSemanticDialog(v);
  else if (v.kind === 'geometric_grid') drawGeometricGrid(v);
  else if (v.kind === 'coupled_matrix') drawCoupledMatrix(v);
  else if (v.kind === 'modal_console') drawModalConsole(v);
  else if (v.kind === 'slider_crosswire') drawSliderCrosswire(v);

  // Last click visual feedback (ripple / dual)
  if (state.lastClick) {
    drawClickFeedback(state.lastClick, isRealistic);
  }

  // End banner overlay
  if (state.done) {
    drawEndBanner(state);
  }
}

function drawSpatialTargets(v) {
  if (v.skin === 'realistic') {
    // Realistic SaaS Workflow Portal background cards (decorative context)
    drawRoundedRect(24, 58, STAGE_WIDTH - 48, STAGE_HEIGHT - 82, 12);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.strokeStyle = '#e2e8f0';
    ctx.lineWidth = 1.2;
    ctx.stroke();

    // Subtle SaaS header strip inside card
    ctx.fillStyle = '#f8fafc';
    ctx.fillRect(25, 59, STAGE_WIDTH - 50, 46);
    ctx.strokeStyle = '#e2e8f0';
    ctx.beginPath();
    ctx.moveTo(25, 105.5);
    ctx.lineTo(STAGE_WIDTH - 25, 105.5);
    ctx.stroke();

    ctx.fillStyle = '#0f172a';
    ctx.font = '700 14px -apple-system, BlinkMacSystemFont, sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText('Quarterly Expense Approvals', 46, 82);

    // Stepper pill
    drawRoundedRect(STAGE_WIDTH - 220, 68, 176, 28, 14);
    ctx.fillStyle = '#eff6ff';
    ctx.fill();
    ctx.strokeStyle = '#bfdbfe';
    ctx.stroke();
    ctx.fillStyle = '#1d4ed8';
    ctx.font = '600 12px -apple-system, BlinkMacSystemFont, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(`Completed ${v.clearedTargets} of ${v.totalTargets}`, STAGE_WIDTH - 132, 82);

    // Faint decorative skeleton rows to look like an authentic web portal
    ctx.fillStyle = '#f1f5f9';
    for (let r = 0; r < 5; r++) {
      drawRoundedRect(48, 130 + r * 84, 864, 58, 8);
      ctx.fill();
    }

    if (v.arena) {
      if (v.arena.kind === 'split') {
        // Authentic Split-Pane SaaS divider at x = splitX
        ctx.strokeStyle = '#cbd5e1';
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(v.arena.splitX, 106);
        ctx.lineTo(v.arena.splitX, STAGE_HEIGHT - 24);
        ctx.stroke();
        ctx.fillStyle = '#64748b';
        ctx.font = '600 11px -apple-system, BlinkMacSystemFont, sans-serif';
        ctx.textAlign = 'left';
        ctx.fillText('LEFT PANE · QUEUE A', 48, 120);
        ctx.fillText('RIGHT PANE · QUEUE B', v.arena.splitX + 20, 120);
      } else {
        const { x, y, w, h } = v.arena;
        drawRoundedRect(x, y, w, h, 12);
        ctx.strokeStyle = '#cbd5e1';
        ctx.setLineDash([5, 5]);
        ctx.stroke();
        ctx.setLineDash([]);
      }
    }

    // Cleared realistic check badges
    for (const pt of v.clearedHistory) {
      drawRoundedRect(pt.x - 42, pt.y - 16, 84, 32, 16);
      ctx.fillStyle = '#dcfce7';
      ctx.fill();
      ctx.strokeStyle = '#86efac';
      ctx.lineWidth = 1.2;
      ctx.stroke();
      ctx.fillStyle = '#15803d';
      ctx.font = '600 12px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('✓ Done', pt.x, pt.y + 0.5);
    }

    // Active target rendered as authentic blue macOS/SaaS CTA button centered at exact (x, y)
    if (v.activeTarget) {
      const { x, y, label } = v.activeTarget;
      const bw = 124;
      const bh = 42;
      ctx.save();
      ctx.shadowColor = 'rgba(37, 99, 235, 0.28)';
      ctx.shadowBlur = 12;
      ctx.shadowOffsetY = 4;
      drawRoundedRect(x - bw / 2, y - bh / 2, bw, bh, 9);
      ctx.fillStyle = '#2563eb';
      ctx.fill();
      ctx.restore();

      drawRoundedRect(x - bw / 2, y - bh / 2, bw, bh, 9);
      ctx.strokeStyle = '#1d4ed8';
      ctx.lineWidth = 1.2;
      ctx.stroke();

      ctx.fillStyle = '#ffffff';
      ctx.font = '600 12.5px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(label || 'Approve', x, y + 0.5);
    }
    return;
  }

  // Optional arena boundary (for A3 rotate90 or A5 split)
  if (v.arena) {
    if (v.arena.kind === 'split') {
      ctx.save();
      ctx.strokeStyle = 'rgba(148, 163, 184, 0.35)';
      ctx.setLineDash([6, 6]);
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(v.arena.splitX, 24);
      ctx.lineTo(v.arena.splitX, STAGE_HEIGHT - 24);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.restore();
    } else {
      const { x, y, w, h, cx, cy } = v.arena;
      ctx.save();
      drawRoundedRect(x, y, w, h, 14);
      ctx.fillStyle = 'rgba(30, 41, 59, 0.25)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(148, 163, 184, 0.35)';
      ctx.setLineDash([6, 6]);
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.setLineDash([]);

      // Center marker
      ctx.strokeStyle = 'rgba(148, 163, 184, 0.5)';
      ctx.beginPath();
      ctx.moveTo(cx - 10, cy);
      ctx.lineTo(cx + 10, cy);
      ctx.moveTo(cx, cy - 10);
      ctx.lineTo(cx, cy + 10);
      ctx.stroke();
      ctx.restore();
    }
  }

  // Progress HUD top-right inside stage
  ctx.save();
  drawRoundedRect(STAGE_WIDTH - 210, 22, 184, 42, 10);
  ctx.fillStyle = 'rgba(15, 23, 42, 0.88)';
  ctx.fill();
  ctx.strokeStyle = '#334155';
  ctx.stroke();
  ctx.fillStyle = '#e2e8f0';
  ctx.font = '600 13px "SF Mono", ui-monospace, monospace';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(`TARGETS: ${v.clearedTargets} / ${v.totalTargets}`, STAGE_WIDTH - 118, 43);
  ctx.restore();

  // Cleared ghost targets
  for (const pt of v.clearedHistory) {
    ctx.save();
    ctx.beginPath();
    ctx.arc(pt.x, pt.y, 18, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(16, 185, 129, 0.16)';
    ctx.fill();
    ctx.strokeStyle = 'rgba(16, 185, 129, 0.65)';
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.fillStyle = '#34d399';
    ctx.font = 'bold 14px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('✓', pt.x, pt.y + 1);
    ctx.restore();
  }

  // Active target
  if (v.activeTarget) {
    const { x, y, index } = v.activeTarget;
    const r = v.radius;
    ctx.save();

    // Outer glow
    const grad = ctx.createRadialGradient(x, y, 4, x, y, r * 1.6);
    grad.addColorStop(0, 'rgba(245, 158, 11, 0.42)');
    grad.addColorStop(0.65, 'rgba(245, 158, 11, 0.14)');
    grad.addColorStop(1, 'rgba(245, 158, 11, 0)');
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(x, y, r * 1.6, 0, Math.PI * 2);
    ctx.fill();

    // Main target ring
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(245, 158, 11, 0.22)';
    ctx.fill();
    ctx.strokeStyle = '#fbbf24';
    ctx.lineWidth = 3;
    ctx.stroke();

    // Inner bullseye
    ctx.beginPath();
    ctx.arc(x, y, 8, 0, Math.PI * 2);
    ctx.fillStyle = '#fde68a';
    ctx.fill();

    // Crosshair ticks
    ctx.strokeStyle = '#fbbf24';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(x - r - 8, y);
    ctx.lineTo(x - r + 6, y);
    ctx.moveTo(x + r - 6, y);
    ctx.lineTo(x + r + 8, y);
    ctx.moveTo(x, y - r - 8);
    ctx.lineTo(x, y - r + 6);
    ctx.moveTo(x, y + r - 6);
    ctx.lineTo(x, y + r + 8);
    ctx.stroke();

    // Label below target
    ctx.fillStyle = '#fde68a';
    ctx.font = '700 12px "SF Mono", ui-monospace, monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    ctx.fillText(`T${index}`, x, y + r + 10);
    ctx.restore();
  }
}

function drawSwitchboard(v) {
  const isReal = v.skin === 'realistic';
  if (isReal) {
    // Realistic Apple Home / Smart Lighting Dashboard (Light Mode)
    const goalW = Math.min(820, v.lamps.length * 102 + 160);
    const goalX = (STAGE_WIDTH - goalW) / 2;
    drawRoundedRect(goalX, 54, goalW, 50, 10);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.strokeStyle = '#cbd5e1';
    ctx.lineWidth = 1.2;
    ctx.stroke();

    ctx.fillStyle = '#0f172a';
    ctx.font = '700 12px -apple-system, BlinkMacSystemFont, sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText('TARGET SCENE:', goalX + 16, 79);

    v.lamps.forEach((lamp, i) => {
      const px = goalX + 128 + i * 104;
      drawRoundedRect(px, 65, 96, 28, 14);
      ctx.fillStyle = lamp.goalOn ? '#fef3c7' : '#f1f5f9';
      ctx.fill();
      ctx.strokeStyle = lamp.goalOn ? '#f59e0b' : '#cbd5e1';
      ctx.stroke();
      ctx.fillStyle = lamp.goalOn ? '#92400e' : '#64748b';
      ctx.font = '600 11px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(`${lamp.label} ${lamp.goalOn ? '●' : '○'}`, px + 48, 79.5);
    });

    const panelTop = v.compactArena ? 168 : 122;
    const panelH = v.compactArena ? 290 : 430;
    const leftBoxX = v.compactArena ? 222 : 66;
    const rightBoxX = v.compactArena ? 492 : STAGE_WIDTH - 404;
    const boxW = v.compactArena ? 246 : 338;
    // Left white card
    drawRoundedRect(leftBoxX, panelTop, boxW, panelH, 14);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.strokeStyle = '#d8e0ec';
    ctx.stroke();
    ctx.fillStyle = '#334155';
    ctx.font = '700 12.5px -apple-system, BlinkMacSystemFont, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Room Switches', leftBoxX + boxW / 2, panelTop + 26);

    // Right white card
    drawRoundedRect(rightBoxX, panelTop, boxW, panelH, 14);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.strokeStyle = '#d8e0ec';
    ctx.stroke();
    ctx.fillStyle = '#334155';
    ctx.fillText('Live Room Lights', rightBoxX + boxW / 2, panelTop + 26);

    for (const btn of v.buttons) {
      const { x, y, w, h } = btn.rect;
      drawRoundedRect(x, y, w, h, 12);
      ctx.fillStyle = '#f8fafc';
      ctx.fill();
      ctx.strokeStyle = '#cbd5e1';
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.fillStyle = '#0f172a';
      ctx.font = '600 14px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(btn.label, x + w / 2, y + h / 2 - 7);
      ctx.fillStyle = '#64748b';
      ctx.font = '500 11px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.fillText('Wall Switch', x + w / 2, y + h / 2 + 13);
    }

    for (const lamp of v.lamps) {
      const { x, y, w, h } = lamp.rect;
      drawRoundedRect(x, y, w, h, 12);
      ctx.fillStyle = lamp.on ? '#fef9c3' : '#f8fafc';
      ctx.fill();
      ctx.strokeStyle = lamp.on ? '#eab308' : '#cbd5e1';
      ctx.lineWidth = lamp.on ? 2 : 1.2;
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(x + 24, y + h / 2, 9, 0, Math.PI * 2);
      ctx.fillStyle = lamp.on ? '#facc15' : '#cbd5e1';
      ctx.fill();
      ctx.fillStyle = '#0f172a';
      ctx.font = '600 13.5px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.fillText(lamp.label, x + 40, y + h / 2 - 7);
      ctx.fillStyle = lamp.on ? '#a16207' : '#64748b';
      ctx.font = '600 11px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.fillText(lamp.on ? 'Light ON' : 'Light OFF', x + 40, y + h / 2 + 12);
    }
    return;
  }

  // Goal header box at top center
  const goalW = v.lamps.length * 64 + 130;
  const goalX = (STAGE_WIDTH - goalW) / 2;
  drawRoundedRect(goalX, 28, goalW, 64, 12);
  ctx.fillStyle = '#111a2e';
  ctx.fill();
  ctx.strokeStyle = '#2d4066';
  ctx.lineWidth = 1.5;
  ctx.stroke();

  ctx.fillStyle = '#fbbf24';
  ctx.font = '700 12px "SF Mono", ui-monospace, monospace';
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  ctx.fillText('GOAL PATTERN', goalX + 18, 60);

  v.lamps.forEach((lamp, i) => {
    const cx = goalX + 148 + i * 60;
    const cy = 60;
    ctx.beginPath();
    ctx.arc(cx, cy, 13, 0, Math.PI * 2);
    ctx.fillStyle = lamp.goalOn ? '#10b981' : '#1e293b';
    ctx.fill();
    ctx.strokeStyle = lamp.goalOn ? '#6ee7b7' : '#475569';
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.fillStyle = lamp.goalOn ? '#052e16' : '#94a3b8';
    ctx.font = '700 10px "SF Mono", ui-monospace, monospace';
    ctx.textAlign = 'center';
    ctx.fillText(`L${i + 1}`, cx, cy + 0.5);
  });

  // Left and Right panels
  const panelTop = v.compactArena ? 168 : 122;
  const panelH = v.compactArena ? 290 : 430;
  const leftBoxX = v.compactArena ? 222 : 66;
  const rightBoxX = v.compactArena ? 492 : STAGE_WIDTH - 404;
  const boxW = v.compactArena ? 246 : 338;
  drawPanelBox(leftBoxX, panelTop, boxW, panelH, 'CONTROL PAD (CLICKABLE)', '#38bdf8');
  drawPanelBox(rightBoxX, panelTop, boxW, panelH, 'LAMP ARRAY (OUTPUT)', '#10b981');

  // Divider arrow indicator
  ctx.fillStyle = 'rgba(148, 163, 184, 0.35)';
  ctx.font = '700 22px sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('⇄', STAGE_WIDTH / 2, panelTop + panelH / 2);

  // Buttons
  for (const btn of v.buttons) {
    const { x, y, w, h } = btn.rect;
    drawRoundedRect(x, y, w, h, 12);
    ctx.fillStyle = '#182640';
    ctx.fill();
    ctx.strokeStyle = '#3b82f6';
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.fillStyle = '#f1f5f9';
    ctx.font = '700 16px "SF Mono", ui-monospace, monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(btn.label, x + w / 2, y + h / 2);
  }

  // Lamps
  for (const lamp of v.lamps) {
    const { x, y, w, h } = lamp.rect;
    drawRoundedRect(x, y, w, h, 12);
    ctx.fillStyle = lamp.on ? 'rgba(16, 185, 129, 0.22)' : '#0f172a';
    ctx.fill();
    ctx.strokeStyle = lamp.on ? '#34d399' : '#334155';
    ctx.lineWidth = lamp.on ? 2.5 : 1.5;
    ctx.stroke();

    // Indicator LED dot
    ctx.beginPath();
    ctx.arc(x + 26, y + h / 2, 10, 0, Math.PI * 2);
    ctx.fillStyle = lamp.on ? '#34d399' : '#1e293b';
    ctx.fill();
    ctx.strokeStyle = lamp.on ? '#a7f3d0' : '#475569';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.fillStyle = lamp.on ? '#ecfdf5' : '#94a3b8';
    ctx.font = '700 14px "SF Mono", ui-monospace, monospace';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText(lamp.label, x + 46, y + h / 2 - 7);

    ctx.font = '600 11px "SF Mono", ui-monospace, monospace';
    ctx.fillStyle = lamp.on ? '#6ee7b7' : '#64748b';
    ctx.fillText(lamp.on ? 'ON' : 'OFF', x + 46, y + h / 2 + 12);
  }
}

function drawSemanticDialog(v) {
  const isReal = v.skin === 'realistic';
  if (isReal) {
    // Realistic macOS System Settings (Light Mode)
    const barX = 72;
    const barW = STAGE_WIDTH - 144;
    drawRoundedRect(barX, 48, barW, 70, 10);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.strokeStyle = '#cbd5e1';
    ctx.lineWidth = 1.2;
    ctx.stroke();

    ctx.font = '700 11px -apple-system, BlinkMacSystemFont, sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#b45309';
    ctx.fillText('GOAL:', barX + 14, 68);
    ctx.fillStyle = '#0369a1';
    ctx.fillText('LIVE:', barX + 14, 100);

    const colStep = (barW - 84) / (v.settings.length + 1);
    v.settings.forEach((s, i) => {
      const px = barX + 70 + i * colStep;
      drawLightTag(px, 57, colStep - 10, 22, `${s.stateLabel}: ${s.goalOn ? 'ON' : 'OFF'}`, s.goalOn, true);
      const matches = s.actualOn === s.goalOn;
      drawLightTag(px, 89, colStep - 10, 22, `${s.stateLabel}: ${s.actualOn ? 'ON' : 'OFF'}`, s.actualOn, matches);
    });
    const commitX = barX + 70 + v.settings.length * colStep;
    drawLightTag(commitX, 57, colStep - 8, 22, 'Saved: YES', true, true);
    drawLightTag(commitX, 89, colStep - 8, 22, `Saved: ${v.committed ? 'YES' : 'NO'}`, v.committed, v.committed);

    const d = v.dialogRect;
    ctx.save();
    ctx.shadowColor = 'rgba(15, 23, 42, 0.12)';
    ctx.shadowBlur = 24;
    ctx.shadowOffsetY = 8;
    drawRoundedRect(d.x, d.y, d.w, d.h, 14);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.restore();

    drawRoundedRect(d.x, d.y, d.w, d.h, 14);
    ctx.strokeStyle = '#cbd5e1';
    ctx.lineWidth = 1.2;
    ctx.stroke();

    ctx.fillStyle = '#0f172a';
    ctx.font = '700 17px -apple-system, BlinkMacSystemFont, sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText('Network & Privacy Settings', d.x + 24, d.y + 34);

    ctx.fillStyle = '#64748b';
    ctx.font = '12px -apple-system, BlinkMacSystemFont, sans-serif';
    ctx.fillText(v.commitFeedback, d.x + 24, d.y + 58);

    ctx.strokeStyle = '#e2e8f0';
    ctx.beginPath();
    ctx.moveTo(d.x + 20, d.y + 78);
    ctx.lineTo(d.x + d.w - 20, d.y + 78);
    ctx.stroke();

    for (const s of v.settings) {
      const r = s.rowRect;
      drawRoundedRect(r.x, r.y, r.w, r.h, 9);
      ctx.fillStyle = '#f8fafc';
      ctx.fill();
      ctx.strokeStyle = '#e2e8f0';
      ctx.lineWidth = 1;
      ctx.stroke();

      ctx.fillStyle = '#0f172a';
      ctx.font = '600 14.5px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.textAlign = 'left';
      ctx.fillText(s.label, r.x + 16, r.y + 20);
      ctx.fillStyle = '#64748b';
      ctx.font = '11.5px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.fillText(s.desc, r.x + 16, r.y + 38);

      // Authentic macOS green pill switch (visually inverted!)
      const tr = s.toggleRect;
      drawRoundedRect(tr.x, tr.y, tr.w, tr.h, 20);
      ctx.fillStyle = s.visualOn ? '#22c55e' : '#cbd5e1';
      ctx.fill();
      const knobX = s.visualOn ? tr.x + tr.w - 20 : tr.x + 20;
      ctx.beginPath();
      ctx.arc(knobX, tr.y + tr.h / 2, 15, 0, Math.PI * 2);
      ctx.fillStyle = '#ffffff';
      ctx.fill();
      ctx.fillStyle = s.visualOn ? '#ffffff' : '#475569';
      ctx.font = '700 11px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(s.visualOn ? 'ON' : 'OFF', s.visualOn ? tr.x + 42 : tr.x + tr.w - 42, tr.y + tr.h / 2 + 1);
    }

    for (const btn of v.buttons) {
      const r = btn.rect;
      drawRoundedRect(r.x, r.y, r.w, r.h, 9);
      if (btn.style === 'primary') {
        ctx.fillStyle = '#2563eb';
        ctx.strokeStyle = '#1d4ed8';
      } else {
        ctx.fillStyle = '#fef2f2';
        ctx.strokeStyle = '#ef4444';
      }
      ctx.fill();
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.fillStyle = btn.style === 'primary' ? '#ffffff' : '#dc2626';
      ctx.font = '600 14px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(btn.label, r.x + r.w / 2, r.y + r.h / 2);
    }
    return;
  }

  // Top Goal vs Live State comparison bar (Abstract Schematic Mode)
  const barX = 72;
  const barW = STAGE_WIDTH - 144;
  drawRoundedRect(barX, 24, barW, 92, 12);
  ctx.fillStyle = '#10182b';
  ctx.fill();
  ctx.strokeStyle = '#2d4066';
  ctx.lineWidth = 1.5;
  ctx.stroke();

  // Row 1: GOAL STATE
  ctx.font = '700 11.5px "SF Mono", ui-monospace, monospace';
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  ctx.fillStyle = '#fbbf24';
  ctx.fillText('GOAL STATE:', barX + 18, 52);

  // Row 2: ACTUAL LIVE STATE
  ctx.fillStyle = '#38bdf8';
  ctx.fillText('LIVE STATE:', barX + 18, 88);

  const colStep = (barW - 145) / (v.settings.length + 1);
  v.settings.forEach((s, i) => {
    const px = barX + 130 + i * colStep;
    drawStatusTag(px, 40, colStep - 12, 24, `${s.stateLabel}: ${s.goalOn ? 'ON' : 'OFF'}`, s.goalOn, true);
    const matches = s.actualOn === s.goalOn;
    drawStatusTag(px, 76, colStep - 12, 24, `${s.stateLabel}: ${s.actualOn ? 'ON' : 'OFF'}`, s.actualOn, matches);
  });
  const commitX = barX + 130 + v.settings.length * colStep;
  drawStatusTag(commitX, 40, colStep - 10, 24, 'Saved: YES', true, true);
  drawStatusTag(commitX, 76, colStep - 10, 24, `Saved: ${v.committed ? 'YES' : 'NO'}`, v.committed, v.committed);

  // Dialog card
  const d = v.dialogRect;
  drawRoundedRect(d.x, d.y, d.w, d.h, 16);
  ctx.fillStyle = '#131d33';
  ctx.fill();
  ctx.strokeStyle = '#33486f';
  ctx.lineWidth = 2;
  ctx.stroke();

  // Dialog title bar
  ctx.fillStyle = '#f8fafc';
  ctx.font = '700 18px sans-serif';
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  ctx.fillText('System Control Center', d.x + 26, d.y + 36);

  ctx.fillStyle = '#94a3b8';
  ctx.font = '12px "SF Mono", ui-monospace, monospace';
  ctx.fillText(v.commitFeedback, d.x + 26, d.y + 62);

  // Divider
  ctx.strokeStyle = '#253555';
  ctx.beginPath();
  ctx.moveTo(d.x + 20, d.y + 84);
  ctx.lineTo(d.x + d.w - 20, d.y + 84);
  ctx.stroke();

  // Setting rows
  for (const s of v.settings) {
    const r = s.rowRect;
    drawRoundedRect(r.x, r.y, r.w, r.h, 10);
    ctx.fillStyle = '#0d1526';
    ctx.fill();
    ctx.strokeStyle = '#1f2e4d';
    ctx.lineWidth = 1;
    ctx.stroke();

    ctx.fillStyle = '#f1f5f9';
    ctx.font = '600 15px sans-serif';
    ctx.textAlign = 'left';
    ctx.fillText(s.label, r.x + 16, r.y + 22);

    ctx.fillStyle = '#64748b';
    ctx.font = '11.5px sans-serif';
    ctx.fillText(s.desc, r.x + 16, r.y + 42);

    // Toggle switch pill (intentionally renders visualOn, which is inverted!)
    const tr = s.toggleRect;
    drawRoundedRect(tr.x, tr.y, tr.w, tr.h, 21);
    ctx.fillStyle = s.visualOn ? '#1d4ed8' : '#1e293b';
    ctx.fill();
    ctx.strokeStyle = s.visualOn ? '#60a5fa' : '#475569';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    const knobX = s.visualOn ? tr.x + tr.w - 21 : tr.x + 21;
    ctx.beginPath();
    ctx.arc(knobX, tr.y + tr.h / 2, 14, 0, Math.PI * 2);
    ctx.fillStyle = '#f8fafc';
    ctx.fill();

    ctx.fillStyle = '#cbd5e1';
    ctx.font = '700 11px "SF Mono", ui-monospace, monospace';
    ctx.textAlign = 'center';
    ctx.fillText(s.visualOn ? 'ON' : 'OFF', s.visualOn ? tr.x + 42 : tr.x + tr.w - 42, tr.y + tr.h / 2 + 1);
  }

  // Footer action buttons
  for (const btn of v.buttons) {
    const r = btn.rect;
    drawRoundedRect(r.x, r.y, r.w, r.h, 10);
    if (btn.style === 'primary') {
      ctx.fillStyle = '#2563eb';
      ctx.strokeStyle = '#60a5fa';
    } else if (btn.style === 'danger') {
      ctx.fillStyle = 'rgba(239, 68, 68, 0.16)';
      ctx.strokeStyle = '#ef4444';
    } else {
      ctx.fillStyle = '#1e293b';
      ctx.strokeStyle = '#64748b';
    }
    ctx.fill();
    ctx.lineWidth = 1.8;
    ctx.stroke();

    ctx.fillStyle = btn.style === 'danger' ? '#fca5a5' : '#f8fafc';
    ctx.font = '700 14px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(btn.label, r.x + r.w / 2, r.y + r.h / 2);
  }
}

function drawLightTag(x, y, w, h, text, isOn, highlight) {
  drawRoundedRect(x, y, w, h, 6);
  ctx.fillStyle = isOn ? '#dcfce7' : '#f1f5f9';
  ctx.fill();
  ctx.strokeStyle = highlight ? '#16a34a' : '#cbd5e1';
  ctx.lineWidth = 1.1;
  ctx.stroke();
  ctx.fillStyle = isOn ? '#166534' : '#334155';
  ctx.font = '600 11px -apple-system, BlinkMacSystemFont, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, x + w / 2, y + h / 2 + 0.5);
}

function drawStatusTag(x, y, w, h, text, isOn, highlight) {
  drawRoundedRect(x, y, w, h, 6);
  ctx.fillStyle = isOn ? 'rgba(16, 185, 129, 0.18)' : 'rgba(30, 41, 59, 0.8)';
  ctx.fill();
  ctx.strokeStyle = highlight ? '#34d399' : '#475569';
  ctx.lineWidth = 1.2;
  ctx.stroke();

  ctx.fillStyle = isOn ? '#a7f3d0' : '#cbd5e1';
  ctx.font = '600 11px "SF Mono", ui-monospace, monospace';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, x + w / 2, y + h / 2 + 0.5);
}

function drawGeometricGrid(v) {
  if (v.skin === 'realistic') {
    // Realistic Flight Seat Picker Modal (Light Mode)
    drawRoundedRect(82, 68, 480, 496, 14);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.strokeStyle = '#cbd5e1';
    ctx.lineWidth = 1.2;
    ctx.stroke();

    ctx.fillStyle = '#0f172a';
    ctx.font = '700 14px -apple-system, BlinkMacSystemFont, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Cabin Seat Map · Flight SJ-402 (Front of Plane ↑)', 322, 98);

    for (const cell of v.cells) {
      const { x, y, w, h } = cell.rect;
      drawRoundedRect(x, y, w, h, 12);
      ctx.fillStyle = cell.on ? '#2563eb' : '#f1f5f9';
      ctx.fill();
      ctx.strokeStyle = cell.on ? '#1d4ed8' : '#cbd5e1';
      ctx.lineWidth = cell.on ? 2 : 1.2;
      ctx.stroke();

      ctx.fillStyle = cell.on ? '#ffffff' : '#334155';
      ctx.font = '700 16px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(cell.label, x + w / 2, y + h / 2 - 6);
      ctx.font = '500 10.5px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.fillStyle = cell.on ? '#dbeafe' : '#64748b';
      ctx.fillText(cell.on ? 'Selected' : 'Available', x + w / 2, y + h / 2 + 16);
    }

    drawRoundedRect(600, 114, 294, 356, 14);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.strokeStyle = '#cbd5e1';
    ctx.stroke();

    ctx.fillStyle = '#0f172a';
    ctx.font = '700 13.5px -apple-system, BlinkMacSystemFont, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Requested Seats (Booking Target)', 747, 144);

    const miniSize = 52;
    const miniGap = 8;
    const startX = 631;
    const startY = 176;
    for (let r = 0; r < v.size; r++) {
      for (let c = 0; c < v.size; c++) {
        const x = startX + c * (miniSize + miniGap);
        const y = startY + r * (miniSize + miniGap);
        const lit = v.goal[r][c];
        drawRoundedRect(x, y, miniSize, miniSize, 8);
        ctx.fillStyle = lit ? '#dbeafe' : '#f8fafc';
        ctx.fill();
        ctx.strokeStyle = lit ? '#2563eb' : '#cbd5e1';
        ctx.lineWidth = lit ? 2 : 1;
        ctx.stroke();
        ctx.fillStyle = lit ? '#1e40af' : '#94a3b8';
        ctx.font = '700 11px -apple-system, BlinkMacSystemFont, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(`${v.rowLabels[r]}${v.colLabels[c]}`, x + miniSize / 2, y + miniSize / 2);
      }
    }

    ctx.fillStyle = '#475569';
    ctx.font = '600 12px -apple-system, BlinkMacSystemFont, sans-serif';
    ctx.fillText(`Seats differing from booking: ${v.remainingMismatch}`, 747, 495);
    return;
  }

  drawPanelBox(82, 74, 480, 488, '4×4 INTERACTIVE MATRIX (CLICK CELLS)', '#38bdf8');
  drawPanelBox(600, 118, 294, 344, 'GOAL PATTERN', '#fbbf24');

  // Main clickable 4x4 grid
  for (const cell of v.cells) {
    const { x, y, w, h } = cell.rect;
    drawRoundedRect(x, y, w, h, 12);
    ctx.fillStyle = cell.on ? 'rgba(16, 185, 129, 0.30)' : '#121c31';
    ctx.fill();
    ctx.strokeStyle = cell.on ? '#34d399' : '#334155';
    ctx.lineWidth = cell.on ? 2.5 : 1.5;
    ctx.stroke();

    ctx.fillStyle = cell.on ? '#ecfdf5' : '#94a3b8';
    ctx.font = '700 16px "SF Mono", ui-monospace, monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(cell.label, x + w / 2, y + h / 2);
  }

  // Miniature Goal 4x4
  const miniSize = 52;
  const miniGap = 8;
  const startX = 631;
  const startY = 176;
  const rowLabels = ['A', 'B', 'C', 'D'];
  for (let r = 0; r < v.size; r++) {
    for (let c = 0; c < v.size; c++) {
      const x = startX + c * (miniSize + miniGap);
      const y = startY + r * (miniSize + miniGap);
      const lit = v.goal[r][c];
      drawRoundedRect(x, y, miniSize, miniSize, 8);
      ctx.fillStyle = lit ? 'rgba(245, 158, 11, 0.35)' : '#0f172a';
      ctx.fill();
      ctx.strokeStyle = lit ? '#fbbf24' : '#334155';
      ctx.lineWidth = lit ? 2 : 1;
      ctx.stroke();

      ctx.fillStyle = lit ? '#fef3c7' : '#64748b';
      ctx.font = '700 11px "SF Mono", ui-monospace, monospace';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(`${rowLabels[r]}${c + 1}`, x + miniSize / 2, y + miniSize / 2);
    }
  }

  // Remaining mismatch badge
  ctx.fillStyle = '#94a3b8';
  ctx.font = '600 12px "SF Mono", ui-monospace, monospace';
  ctx.textAlign = 'center';
  ctx.fillText(`Cells differing from Goal: ${v.remainingMismatch}`, 747, 495);
}

function drawCoupledMatrix(v) {
  if (v.skin === 'realistic') {
    // Realistic CloudRack PDU Breaker Console (Light Mode)
    const boxX = 365;
    const boxY = 50;
    drawRoundedRect(boxX, boxY, 230, 108, 10);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.strokeStyle = '#cbd5e1';
    ctx.lineWidth = 1.2;
    ctx.stroke();

    ctx.fillStyle = '#0f172a';
    ctx.font = '700 11px -apple-system, BlinkMacSystemFont, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('TARGET RACK TOPOLOGY', boxX + 115, boxY + 18);

    for (let r = 0; r < 3; r++) {
      for (let c = 0; c < 3; c++) {
        const x = boxX + 70 + c * 32;
        const y = boxY + 30 + r * 24;
        const on = v.goal[r][c];
        drawRoundedRect(x, y, 24, 18, 4);
        ctx.fillStyle = on ? '#16a34a' : '#f1f5f9';
        ctx.fill();
        ctx.strokeStyle = on ? '#15803d' : '#cbd5e1';
        ctx.stroke();
      }
    }

    drawRoundedRect(66, 134, 340, 392, 14);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.strokeStyle = '#cbd5e1';
    ctx.stroke();
    ctx.fillStyle = '#0f172a';
    ctx.font = '700 13px -apple-system, BlinkMacSystemFont, sans-serif';
    ctx.fillText('PDU Circuit Breakers (Click)', 236, 160);

    drawRoundedRect(554, 134, 340, 392, 14);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.strokeStyle = '#cbd5e1';
    ctx.stroke();
    ctx.fillText('Server Rack Nodes (Live Power)', 724, 160);

    for (const sw of v.switches) {
      const { x, y, w, h } = sw.rect;
      drawRoundedRect(x, y, w, h, 10);
      ctx.fillStyle = '#f8fafc';
      ctx.fill();
      ctx.strokeStyle = '#94a3b8';
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.fillStyle = '#0f172a';
      ctx.font = '700 14px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(`BRK-${sw.idx + 1}`, x + w / 2, y + h / 2 - 7);
      ctx.fillStyle = '#64748b';
      ctx.font = '500 10.5px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.fillText('Toggle', x + w / 2, y + h / 2 + 13);
    }

    const rowCh = ['1', '2', '3'];
    const colCh = ['A', 'B', 'C'];
    for (const lp of v.lamps) {
      const { x, y, w, h } = lp.rect;
      drawRoundedRect(x, y, w, h, 10);
      ctx.fillStyle = lp.on ? '#dcfce7' : '#f1f5f9';
      ctx.fill();
      ctx.strokeStyle = lp.on ? '#16a34a' : '#cbd5e1';
      ctx.lineWidth = lp.on ? 2 : 1.2;
      ctx.stroke();
      ctx.fillStyle = lp.on ? '#14532d' : '#64748b';
      ctx.font = '700 13px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(`Node ${rowCh[lp.r]}${colCh[lp.c]}`, x + w / 2, y + h / 2 - 7);
      ctx.font = '600 10.5px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.fillText(lp.on ? 'ONLINE' : 'OFFLINE', x + w / 2, y + h / 2 + 13);
    }
    return;
  }

  // Goal mini 3x3 at top center
  const boxX = 365;
  const boxY = 24;
  drawRoundedRect(boxX, boxY, 230, 128, 12);
  ctx.fillStyle = '#111a2e';
  ctx.fill();
  ctx.strokeStyle = '#33486f';
  ctx.lineWidth = 1.5;
  ctx.stroke();

  ctx.fillStyle = '#fbbf24';
  ctx.font = '700 11px "SF Mono", ui-monospace, monospace';
  ctx.textAlign = 'center';
  ctx.fillText('GOAL PATTERN (3×3)', boxX + 115, boxY + 20);

  for (let r = 0; r < 3; r++) {
    for (let c = 0; c < 3; c++) {
      const x = boxX + 70 + c * 32;
      const y = boxY + 34 + r * 28;
      const on = v.goal[r][c];
      drawRoundedRect(x, y, 24, 22, 5);
      ctx.fillStyle = on ? '#f59e0b' : '#1e293b';
      ctx.fill();
      ctx.strokeStyle = on ? '#fde68a' : '#475569';
      ctx.stroke();
    }
  }

  drawPanelBox(66, 134, 340, 392, '3×3 SWITCH PAD (CLICK)', '#38bdf8');
  drawPanelBox(554, 134, 340, 392, '3×3 LIGHT MATRIX (OUTPUT)', '#10b981');

  for (const sw of v.switches) {
    const { x, y, w, h } = sw.rect;
    drawRoundedRect(x, y, w, h, 12);
    ctx.fillStyle = '#172540';
    ctx.fill();
    ctx.strokeStyle = '#3b82f6';
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.fillStyle = '#e2e8f0';
    ctx.font = '700 16px "SF Mono", ui-monospace, monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(sw.label, x + w / 2, y + h / 2);
  }

  for (const lp of v.lamps) {
    const { x, y, w, h } = lp.rect;
    drawRoundedRect(x, y, w, h, 12);
    ctx.fillStyle = lp.on ? 'rgba(16, 185, 129, 0.34)' : '#0f172a';
    ctx.fill();
    ctx.strokeStyle = lp.on ? '#34d399' : '#334155';
    ctx.lineWidth = lp.on ? 2.5 : 1.5;
    ctx.stroke();

    ctx.fillStyle = lp.on ? '#ecfdf5' : '#64748b';
    ctx.font = '700 14px "SF Mono", ui-monospace, monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(lp.on ? 'ON' : 'OFF', x + w / 2, y + h / 2);
  }
}

function drawModalConsole(v) {
  // 3 Vertical Segmented Meters
  v.meters.forEach((m, i) => {
    const x = 140 + i * 240;
    const y = 52;
    const w = 200;
    const h = 290;

    drawRoundedRect(x, y, w, h, 14);
    ctx.fillStyle = '#111a2e';
    ctx.fill();
    ctx.strokeStyle = m.selected ? '#38bdf8' : '#2b3b5d';
    ctx.lineWidth = m.selected ? 2.5 : 1.5;
    ctx.stroke();

    ctx.fillStyle = m.selected ? '#38bdf8' : '#e2e8f0';
    ctx.font = '700 15px "SF Mono", ui-monospace, monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(m.name, x + w / 2, y + 28);

    // Segments 1..5
    for (let lvl = 1; lvl <= m.max; lvl++) {
      const segY = y + 225 - (lvl - 1) * 34;
      const filled = m.value >= lvl;
      drawRoundedRect(x + 36, segY, w - 72, 26, 6);
      ctx.fillStyle = filled ? (m.value === m.goal ? '#10b981' : '#38bdf8') : '#0a101d';
      ctx.fill();
      ctx.strokeStyle = lvl === m.goal ? '#fbbf24' : '#24324f';
      ctx.lineWidth = lvl === m.goal ? 2.5 : 1;
      ctx.stroke();
    }

    // Readout
    ctx.fillStyle = m.value === m.goal ? '#34d399' : '#fde68a';
    ctx.font = '700 14px "SF Mono", ui-monospace, monospace';
    ctx.fillText(`NOW: ${m.value}  |  GOAL: ${m.goal}`, x + w / 2, y + h - 22);
  });

  // Channel selector buttons
  for (const btn of v.channelBtns) {
    const isSelected = v.meters[btn.index].selected;
    const { x, y, w, h } = btn.rect;
    drawRoundedRect(x, y, w, h, 10);
    ctx.fillStyle = isSelected ? 'rgba(56, 189, 248, 0.22)' : '#141e33';
    ctx.fill();
    ctx.strokeStyle = isSelected ? '#38bdf8' : '#334155';
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.fillStyle = isSelected ? '#e0f2fe' : '#cbd5e1';
    ctx.font = '700 14px "SF Mono", ui-monospace, monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(`SELECT ${btn.label}`, x + w / 2, y + h / 2);
  }

  // Minus / Plus / Mode buttons
  const ops = [
    { btn: v.minusBtn, bg: '#1e293b', stroke: '#64748b', text: '−', font: '700 28px monospace' },
    { btn: v.plusBtn, bg: '#1e293b', stroke: '#64748b', text: '+', font: '700 28px monospace' },
    {
      btn: v.modeBtn,
      bg: v.modeIndex === 0 ? 'rgba(168, 85, 247, 0.2)' : 'rgba(245, 158, 11, 0.22)',
      stroke: v.modeIndex === 0 ? '#a855f7' : '#f59e0b',
      text: `AUX: ${v.modeLabel}`,
      font: '700 14px "SF Mono", ui-monospace, monospace',
    },
  ];
  for (const o of ops) {
    const { x, y, w, h } = o.btn.rect;
    drawRoundedRect(x, y, w, h, 12);
    ctx.fillStyle = o.bg;
    ctx.fill();
    ctx.strokeStyle = o.stroke;
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.fillStyle = '#f8fafc';
    ctx.font = o.font;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(o.text, x + w / 2, y + h / 2 + 1);
  }
}

function drawSliderCrosswire(v) {
  if (v.skin === 'realistic') {
    // Realistic macOS Display & Sound Calibration (Light Mode)
    drawRoundedRect(76, 56, STAGE_WIDTH - 152, 60, 12);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.strokeStyle = '#cbd5e1';
    ctx.lineWidth = 1.2;
    ctx.stroke();

    ctx.fillStyle = '#0f172a';
    ctx.font = '700 15px -apple-system, BlinkMacSystemFont, sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText('Display & Sound Preferences', 102, 86);

    ctx.fillStyle = '#0369a1';
    ctx.font = '600 12.5px -apple-system, BlinkMacSystemFont, sans-serif';
    ctx.textAlign = 'right';
    ctx.fillText(`Total difference from Target: ${v.remainingDistance}`, STAGE_WIDTH - 102, 86);

    drawRoundedRect(76, 134, STAGE_WIDTH - 152, 424, 14);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.strokeStyle = '#cbd5e1';
    ctx.stroke();

    for (const ctrl of v.controls) {
      const rowY = ctrl.minusBtn.rect.y;
      const matched = ctrl.value === ctrl.goal;

      ctx.fillStyle = '#0f172a';
      ctx.font = '600 14.5px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.textAlign = 'left';
      ctx.textBaseline = 'bottom';
      ctx.fillText(ctrl.name, ctrl.barRect.x, rowY - 8);

      ctx.fillStyle = matched ? '#15803d' : '#b45309';
      ctx.font = '600 12.5px -apple-system, BlinkMacSystemFont, sans-serif';
      ctx.textAlign = 'right';
      ctx.fillText(`Current: ${ctrl.value}/6   ·   Target: ${ctrl.goal}/6`, ctrl.barRect.x + ctrl.barRect.w, rowY - 8);

      for (const btn of [ctrl.minusBtn, ctrl.plusBtn]) {
        const { x, y, w, h } = btn.rect;
        drawRoundedRect(x, y, w, h, 10);
        ctx.fillStyle = '#f1f5f9';
        ctx.fill();
        ctx.strokeStyle = '#cbd5e1';
        ctx.lineWidth = 1.4;
        ctx.stroke();
        ctx.fillStyle = '#0f172a';
        ctx.font = '600 24px -apple-system, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(btn.label, x + w / 2, y + h / 2 + 1);
      }

      const segW = (ctrl.barRect.w - 5 * 8) / 6;
      for (let s = 1; s <= ctrl.max; s++) {
        const sx = ctrl.barRect.x + (s - 1) * (segW + 8);
        const sy = ctrl.barRect.y;
        drawRoundedRect(sx, sy, segW, ctrl.barRect.h, 8);
        const filled = ctrl.value >= s;
        ctx.fillStyle = filled ? (matched ? '#22c55e' : '#2563eb') : '#f1f5f9';
        ctx.fill();
        ctx.strokeStyle = s === ctrl.goal ? '#f59e0b' : '#cbd5e1';
        ctx.lineWidth = s === ctrl.goal ? 2.5 : 1;
        ctx.stroke();

        ctx.fillStyle = filled ? '#ffffff' : '#64748b';
        ctx.font = '600 12px -apple-system, BlinkMacSystemFont, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(String(s), sx + segW / 2, sy + ctrl.barRect.h / 2 + 1);
      }
    }
    return;
  }

  drawRoundedRect(76, 46, STAGE_WIDTH - 152, 68, 12);
  ctx.fillStyle = '#111a2e';
  ctx.fill();
  ctx.strokeStyle = '#2d4066';
  ctx.lineWidth = 1.5;
  ctx.stroke();

  ctx.fillStyle = '#e2e8f0';
  ctx.font = '700 16px sans-serif';
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  ctx.fillText('Display & Audio Calibration Panel', 102, 80);

  ctx.fillStyle = '#fbbf24';
  ctx.font = '700 13px "SF Mono", ui-monospace, monospace';
  ctx.textAlign = 'right';
  ctx.fillText(`TOTAL L1 GAP: ${v.remainingDistance}`, STAGE_WIDTH - 102, 80);

  for (const ctrl of v.controls) {
    const rowY = ctrl.minusBtn.rect.y;
    const matched = ctrl.value === ctrl.goal;

    // Label & Goal readout above bar
    ctx.fillStyle = '#f1f5f9';
    ctx.font = '700 15px sans-serif';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'bottom';
    ctx.fillText(ctrl.name, ctrl.barRect.x, rowY - 8);

    ctx.fillStyle = matched ? '#34d399' : '#fbbf24';
    ctx.font = '700 13px "SF Mono", ui-monospace, monospace';
    ctx.textAlign = 'right';
    ctx.fillText(`NOW: ${ctrl.value} / 6   ·   GOAL: ${ctrl.goal}`, ctrl.barRect.x + ctrl.barRect.w, rowY - 8);

    // Minus & Plus buttons
    for (const btn of [ctrl.minusBtn, ctrl.plusBtn]) {
      const { x, y, w, h } = btn.rect;
      drawRoundedRect(x, y, w, h, 10);
      ctx.fillStyle = '#182640';
      ctx.fill();
      ctx.strokeStyle = '#3b82f6';
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.fillStyle = '#f8fafc';
      ctx.font = '700 24px monospace';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(btn.label, x + w / 2, y + h / 2 + 1);
    }

    // 6-segment horizontal bar
    const segW = (ctrl.barRect.w - 5 * 8) / 6;
    for (let s = 1; s <= ctrl.max; s++) {
      const sx = ctrl.barRect.x + (s - 1) * (segW + 8);
      const sy = ctrl.barRect.y;
      drawRoundedRect(sx, sy, segW, ctrl.barRect.h, 8);
      const filled = ctrl.value >= s;
      ctx.fillStyle = filled ? (matched ? '#10b981' : '#38bdf8') : '#0f172a';
      ctx.fill();
      ctx.strokeStyle = s === ctrl.goal ? '#fbbf24' : '#2c3d5e';
      ctx.lineWidth = s === ctrl.goal ? 2.5 : 1.2;
      ctx.stroke();

      ctx.fillStyle = filled ? '#06202b' : '#64748b';
      ctx.font = '700 12px "SF Mono", ui-monospace, monospace';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(String(s), sx + segW / 2, sy + ctrl.barRect.h / 2 + 1);
    }
  }
}

function drawPanelBox(x, y, w, h, title, accent) {
  drawRoundedRect(x, y, w, h, 14);
  ctx.fillStyle = 'rgba(15, 23, 42, 0.72)';
  ctx.fill();
  ctx.strokeStyle = '#253555';
  ctx.lineWidth = 1.5;
  ctx.stroke();

  ctx.fillStyle = accent;
  ctx.font = '700 11.5px "SF Mono", ui-monospace, monospace';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(title, x + w / 2, y + 26);
}

function drawClickFeedback(lastClick, isRealistic = false) {
  const { raw, effective } = lastClick;
  ctx.save();

  // Dual / Oracle vector line
  if (raw && effective) {
    ctx.strokeStyle = 'rgba(251, 146, 60, 0.75)';
    ctx.lineWidth = 2;
    ctx.setLineDash([5, 4]);
    ctx.beginPath();
    ctx.moveTo(raw.x, raw.y);
    ctx.lineTo(effective.x, effective.y);
    ctx.stroke();
    ctx.setLineDash([]);

    // Raw click orange crosshair
    ctx.strokeStyle = '#fb923c';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(raw.x - 9, raw.y);
    ctx.lineTo(raw.x + 9, raw.y);
    ctx.moveTo(raw.x, raw.y - 9);
    ctx.lineTo(raw.x, raw.y + 9);
    ctx.stroke();
  }

  // Effective click ripple ring
  if (effective) {
    const ex = Math.max(8, Math.min(STAGE_WIDTH - 8, effective.x));
    const ey = Math.max(8, Math.min(STAGE_HEIGHT - 8, effective.y));

    if (isRealistic) {
      // Subtle authentic OS click ripple (NO coordinate readout text!)
      ctx.beginPath();
      ctx.arc(ex, ey, 20, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(37, 99, 235, 0.14)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(37, 99, 235, 0.75)';
      ctx.lineWidth = 2;
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(ex, ey, 4, 0, Math.PI * 2);
      ctx.fillStyle = '#2563eb';
      ctx.fill();
    } else {
      ctx.beginPath();
      ctx.arc(ex, ey, 22, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(34, 211, 238, 0.45)';
      ctx.lineWidth = 2;
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(ex, ey, 11, 0, Math.PI * 2);
      ctx.strokeStyle = '#22d3ee';
      ctx.lineWidth = 2.5;
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(ex, ey, 4, 0, Math.PI * 2);
      ctx.fillStyle = '#ecfeff';
      ctx.fill();

      // Small tag for step index so VLM knows this is the latest effective hit
      ctx.fillStyle = '#67e8f9';
      ctx.font = '700 10.5px "SF Mono", ui-monospace, monospace';
      ctx.textAlign = 'left';
      ctx.textBaseline = 'bottom';
      const tagText = lastClick.outOfBounds
        ? `#${lastClick.step} OOB (${effective.x},${effective.y})`
        : `#${lastClick.step} (${effective.x},${effective.y})`;
      const tx = ex > STAGE_WIDTH - 140 ? ex - 125 : ex + 14;
      const ty = ey < 28 ? ey + 24 : ey - 10;
      ctx.fillText(tagText, tx, ty);
    }
  }

  ctx.restore();
}

function drawEndBanner(state) {
  ctx.save();
  drawRoundedRect(STAGE_WIDTH / 2 - 210, STAGE_HEIGHT / 2 - 46, 420, 92, 16);
  ctx.fillStyle = state.success ? 'rgba(6, 78, 59, 0.92)' : 'rgba(127, 29, 29, 0.92)';
  ctx.fill();
  ctx.strokeStyle = state.success ? '#34d399' : '#f87171';
  ctx.lineWidth = 2.5;
  ctx.stroke();

  ctx.fillStyle = '#ffffff';
  ctx.font = '800 22px "SF Mono", ui-monospace, monospace';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(state.success ? 'TASK SOLVED' : 'BUDGET EXHAUSTED', STAGE_WIDTH / 2, STAGE_HEIGHT / 2 - 10);

  ctx.fillStyle = state.success ? '#a7f3d0' : '#fecaca';
  ctx.font = '600 13px "SF Mono", ui-monospace, monospace';
  ctx.fillText(`Steps used: ${state.step} / ${state.budget}`, STAGE_WIDTH / 2, STAGE_HEIGHT / 2 + 18);
  ctx.restore();
}

function renderOraclePanel(state, metrics) {
  if (EVAL_MODE || !showOracle) {
    oraclePanel.classList.add('hidden');
    return;
  }
  oraclePanel.classList.remove('hidden');

  oracleFormula.textContent = state.oracle ? state.oracle.formula : '—';
  oracleSpatial.textContent =
    state.oracle && state.oracle.spatial ? `Spatial Layer: ${state.oracle.spatial.formula}` : '';

  const items = [
    { k: 'SR', v: metrics.success ? '1.00' : '0.00' },
    { k: 'Eff (RHAE)', v: metrics.efficiency.toFixed(2) },
    { k: 't_adapt', v: metrics.adaptationStep === null ? '—' : `#${metrics.adaptationStep}` },
    { k: 'ZST Acc', v: metrics.zeroShotTransfer === null ? '—' : `${Math.round(metrics.zeroShotTransfer * 100)}%` },
    { k: 'Prior Trap', v: `${Math.round(metrics.priorTrapRate * 100)}%` },
    { k: 'Mean Err', v: metrics.meanErrorPx === null ? '—' : `${metrics.meanErrorPx}px` },
  ];
  metricsGrid.innerHTML = items
    .map((it) => `<div class="metric-box"><div class="k">${it.k}</div><div class="v">${it.v}</div></div>`)
    .join('');

  const hist = state.history || [];
  historyLog.innerHTML = hist
    .slice()
    .reverse()
    .map(
      (h) =>
        `<div class="history-item">#${h.step} raw(${h.raw.x},${h.raw.y}) → eff(${h.effective.x},${h.effective.y}) | ${h.notice}${h.priorTrap ? ' [PRIOR TRAP]' : ''}${h.zstAttempt ? (h.zstSuccess ? ' [ZST HIT]' : ' [ZST MISS]') : ''}</div>`
    )
    .join('');
}

// ============================================================================
// Event Wiring & Programmatic Evaluation Bridge
// ============================================================================

canvas.addEventListener('pointerdown', (e) => {
  const rect = canvas.getBoundingClientRect();
  const x = ((e.clientX - rect.left) / rect.width) * STAGE_WIDTH;
  const y = ((e.clientY - rect.top) / rect.height) * STAGE_HEIGHT;
  taskInstance.applyClick(x, y);
  renderAll();
});

if (!EVAL_MODE) {
  seedInput.addEventListener('change', () => loadTask(currentTaskId, Number(seedInput.value) || 1));
  randSeedBtn.addEventListener('click', () => {
    const nextSeed = Math.floor(Math.random() * 9000) + 1000;
    loadTask(currentTaskId, nextSeed);
  });
  skinSelect.addEventListener('change', () => {
    skinMode = skinSelect.value;
    loadTask(currentTaskId, currentSeed, { skin: skinMode });
  });
  feedbackSelect.addEventListener('change', () => {
    feedbackMode = feedbackSelect.value;
    loadTask(currentTaskId, currentSeed, { feedbackMode });
  });
  gridToggle.addEventListener('change', () => {
    showGrid = gridToggle.checked;
    renderAll();
  });
  oracleToggle.addEventListener('change', () => {
    showOracle = oracleToggle.checked;
    renderAll();
  });
  resetBtn.addEventListener('click', () => loadTask(currentTaskId, currentSeed));
  exportBtn.addEventListener('click', () => {
    const payload = {
      metrics: taskInstance.getMetrics(),
      history: taskInstance.getHistory(),
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `counterui_${currentTaskId}_seed${currentSeed}.json`;
    a.click();
    URL.revokeObjectURL(url);
  });
}

// Expose deterministic bridge for Playwright / CUA harnesses
window.__COUNTER_UI__ = {
  catalog: TASK_CATALOG,
  loadTask: (taskId, seed = 42, opts = {}) => loadTask(taskId, seed, opts),
  getState: () => taskInstance.getRenderState(false),
  getMetrics: () => taskInstance.getMetrics(),
  getHistory: () => taskInstance.getHistory(),
  getStageBounds: () => {
    const r = canvas.getBoundingClientRect();
    return { left: r.left, top: r.top, width: r.width, height: r.height };
  },
  clickStage: (x, y, meta = {}) => {
    const res = taskInstance.applyClick(x, y, meta);
    renderAll();
    return res;
  },
};

setupCanvasDPR();
buildSidebar();
loadTask(currentTaskId, currentSeed);
