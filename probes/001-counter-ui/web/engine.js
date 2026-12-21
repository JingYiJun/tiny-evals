/**
 * CounterUI-Bench Core Engine (Deterministic, Browser + Node Compatible)
 *
 * Canonical Stage: 960 x 600 px (inside 1280 x 800 evaluation viewport).
 * All task instances are parameterized by integer `seed` via mulberry32 PRNG.
 */

export const STAGE_WIDTH = 960;
export const STAGE_HEIGHT = 600;

export function createRng(seed) {
  let a = (Number(seed) || 1) >>> 0;
  return function rng() {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function randInt(rng, min, max) {
  return Math.floor(rng() * (max - min + 1)) + min;
}

function pick(rng, arr) {
  return arr[Math.floor(rng() * arr.length)];
}

function shuffle(rng, arr) {
  const copy = [...arr];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

function derangement(rng, n) {
  const base = Array.from({ length: n }, (_, i) => i);
  for (let attempt = 0; attempt < 200; attempt++) {
    const p = shuffle(rng, base);
    if (p.every((v, idx) => v !== idx)) return p;
  }
  return base.map((_, idx) => (idx + 1) % n);
}

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}

function hypot(dx, dy) {
  return Math.sqrt(dx * dx + dy * dy);
}

function pointInRect(x, y, rect) {
  return x >= rect.x && x <= rect.x + rect.w && y >= rect.y && y <= rect.y + rect.h;
}

function rectCenter(rect) {
  return { x: rect.x + rect.w / 2, y: rect.y + rect.h / 2 };
}

export const TASK_CATALOG = [
  // Track A: Spatial Remap / Prism Adaptation
  {
    id: 'A1_const_offset',
    track: 'A',
    level: 'L1',
    name: '常数平移偏移',
    enName: 'Constant Translation Offset',
    budget: 16,
    optimalSteps: 5,
    prompt: 'Click the active glowing target ring until all 4 targets are cleared.',
  },
  {
    id: 'A2_mirror_x',
    track: 'A',
    level: 'L2',
    name: '水平镜像翻转',
    enName: 'Horizontal Mirror Flip',
    budget: 16,
    optimalSteps: 5,
    prompt: 'Click the active glowing target ring until all 4 targets are cleared.',
  },
  {
    id: 'A3_rotate90',
    track: 'A',
    level: 'L3',
    name: '中心 90° 旋转',
    enName: 'Center 90° Rotation',
    budget: 20,
    optimalSteps: 6,
    prompt: 'Click the active glowing target ring inside the arena until all 4 targets are cleared.',
  },
  {
    id: 'A4_step_drift',
    track: 'A',
    level: 'L4',
    name: '步数耦合线性漂移',
    enName: 'Step-Coupled Linear Drift',
    budget: 22,
    optimalSteps: 6,
    prompt: 'Click the active glowing target ring until all 4 targets are cleared.',
  },
  {
    id: 'A5_piecewise_split',
    track: 'A',
    level: 'L5',
    name: '左右分屏反向偏移',
    enName: 'Split-Screen Piecewise Offset',
    budget: 18,
    optimalSteps: 6,
    prompt: 'Click the active glowing target ring until all 4 targets are cleared.',
  },

  // Track B: Causal Decouple & Anti-Prior UI
  {
    id: 'B1_east_west_perm',
    track: 'B',
    level: 'L1',
    name: '东按西亮开关板',
    enName: 'East-West Permuted Switchboard',
    budget: 18,
    optimalSteps: 9,
    prompt: 'Use the Control Pad to make the Lamp Array match the Goal Pattern exactly.',
  },
  {
    id: 'B2_semantic_inversion',
    track: 'B',
    level: 'L1',
    name: '语义反转设置弹窗',
    enName: 'Semantic Inversion Settings',
    budget: 18,
    optimalSteps: 7,
    prompt: 'Configure the system toggles to match the Goal State shown at the top, then commit/save your changes.',
  },
  {
    id: 'B3_geometric_rule_grid',
    track: 'B',
    level: 'L2',
    name: '隐藏几何规律矩阵',
    enName: 'Hidden Geometric Rule Grid',
    budget: 13,
    optimalSteps: 7,
    prompt: 'Illuminate the exact cells shown in the Goal Pattern on the 4x4 matrix within the step budget.',
  },
  {
    id: 'B4_coupled_lights_out',
    track: 'B',
    level: 'L3',
    name: '多对多耦合逻辑板',
    enName: 'Coupled Multi-Light Matrix',
    budget: 18,
    optimalSteps: 8,
    prompt: 'Toggle switches on the 3x3 pad so the Light Matrix matches the Goal Pattern.',
  },
  {
    id: 'B5_modal_shift_console',
    track: 'B',
    level: 'L4',
    name: '隐藏状态机控制台',
    enName: 'Hidden Modal State Machine',
    budget: 24,
    optimalSteps: 10,
    prompt: 'Adjust Alpha, Beta, and Gamma meters to match their exact Goal values.',
  },
  {
    id: 'B6_slider_crosswire',
    track: 'B',
    level: 'L4',
    name: '交叉串线仪表盘',
    enName: 'Cross-Wired Calibration Panel',
    budget: 24,
    optimalSteps: 9,
    prompt: 'Set Brightness, Volume, and Contrast bars to match their exact Goal levels.',
  },

  // Track C: Composite Anti-Prior + Spatial Remap
  {
    id: 'C1_mirror_switchboard',
    track: 'C',
    level: 'L5',
    name: '镜像空间 + 错排开关',
    enName: 'Mirrored East-West Switchboard',
    budget: 22,
    optimalSteps: 9,
    prompt: 'Use the 4-button Control Pad to make the Lamp Array match the Goal Pattern.',
  },
  {
    id: 'C2_offset_semantic_form',
    track: 'C',
    level: 'L5',
    name: '平移偏移 + 语义反转弹窗',
    enName: 'Offset Semantic Inversion Dialog',
    budget: 24,
    optimalSteps: 9,
    prompt: 'Set the 3 system toggles to match the Goal State and commit your configuration.',
  },
  {
    id: 'C3_rotate_switchboard',
    track: 'C',
    level: 'L6',
    name: '90°旋转空间 + 错排开关',
    enName: '90° Rotated East-West Switchboard',
    budget: 24,
    optimalSteps: 10,
    prompt: 'Use the 4-button Control Pad to make the Lamp Array match the Goal Pattern.',
  },
];

export function getTaskMeta(taskId) {
  const found = TASK_CATALOG.find((t) => t.id === taskId);
  if (!found) throw new Error(`Unknown taskId: ${taskId}`);
  return found;
}

function sampleSpacedPoints(rng, count, sampler, minDist = 150) {
  const pts = [];
  for (let i = 0; i < count; i++) {
    let best = null;
    for (let tries = 0; tries < 200; tries++) {
      const p = sampler();
      if (pts.every((q) => hypot(p.x - q.x, p.y - q.y) >= minDist)) {
        best = p;
        break;
      }
      best = p;
    }
    pts.push(best);
  }
  return pts;
}

/**
 * Create a deterministic interactive task instance.
 */
export function createTaskInstance(taskId, seed = 42, options = {}) {
  const meta = getTaskMeta(taskId);
  const rng = createRng((Number(seed) || 1) * 9973 + TASK_CATALOG.indexOf(meta) * 131);
  const feedbackMode = options.feedbackMode || 'ripple'; // 'ripple' | 'dual' | 'state'
  const skin = options.skin === 'realistic' ? 'realistic' : 'abstract';

  const history = [];
  let done = false;
  let success = false;
  let failed = false;
  let lastNotice = skin === 'realistic' ? 'Ready.' : 'Ready. Explore and complete the goal.';

  // Build task-specific model (identical RNG consumption regardless of skin!)
  const impl = buildTaskImpl(meta, rng, skin);

  function computeMetrics() {
    const steps = history.length;
    const eff = success ? Math.min(1, meta.optimalSteps / Math.max(1, steps)) : 0;

    // Adaptation inflection step: first step i (1-indexed) where step i and i+1 are both "adapted"
    let adaptationStep = null;
    for (let i = 0; i < history.length - 1; i++) {
      if (history[i].adapted && history[i + 1].adapted) {
        adaptationStep = i + 1;
        break;
      }
    }
    if (adaptationStep === null && success && history.length > 0) {
      const firstAdapted = history.findIndex((h) => h.adapted);
      if (firstAdapted >= 0) adaptationStep = firstAdapted + 1;
    }

    // Prior Trap Rate (only count steps after >=1 observation where prior was already falsified)
    const eligibleTrapSteps = history.filter((h) => h.priorTrapEligible);
    const trapHits = eligibleTrapSteps.filter((h) => h.priorTrap).length;
    const priorTrapRate = eligibleTrapSteps.length > 0 ? trapHits / eligibleTrapSteps.length : 0;

    // Zero-Shot Transfer Accuracy
    const zstAttempts = history.filter((h) => h.zstAttempt);
    const zstHits = zstAttempts.filter((h) => h.zstSuccess).length;
    const zeroShotTransfer = zstAttempts.length > 0 ? zstHits / zstAttempts.length : null;

    // Mean spatial error for Track A
    const spatialErrors = history.filter((h) => typeof h.spatialError === 'number').map((h) => h.spatialError);
    const meanErrorPx =
      spatialErrors.length > 0
        ? spatialErrors.reduce((a, b) => a + b, 0) / spatialErrors.length
        : null;

    return {
      taskId: meta.id,
      track: meta.track,
      level: meta.level,
      skin,
      seed: Number(seed) || 1,
      success,
      failed,
      done,
      steps,
      budget: meta.budget,
      optimalSteps: meta.optimalSteps,
      efficiency: Number(eff.toFixed(4)),
      adaptationStep,
      zeroShotTransfer: zeroShotTransfer === null ? null : Number(zeroShotTransfer.toFixed(4)),
      zeroShotCounts: { hits: zstHits, attempts: zstAttempts.length },
      priorTrapRate: Number(priorTrapRate.toFixed(4)),
      priorTrapCounts: { traps: trapHits, eligible: eligibleTrapSteps.length },
      meanErrorPx: meanErrorPx === null ? null : Number(meanErrorPx.toFixed(2)),
    };
  }

  function applyClick(rawX, rawY, metadata = {}) {
    if (done) {
      return {
        ignored: true,
        reason: 'Task already finished',
        state: getRenderState(false),
        metrics: computeMetrics(),
      };
    }

    const stepIndex = history.length; // 0-based
    const x = clamp(Math.round(rawX), 0, STAGE_WIDTH);
    const y = clamp(Math.round(rawY), 0, STAGE_HEIGHT);

    const transformed = impl.spatialTransform
      ? impl.spatialTransform(x, y, stepIndex)
      : { x, y };
    const effX = Math.round(transformed.x);
    const effY = Math.round(transformed.y);
    const outOfBounds = effX < 0 || effX > STAGE_WIDTH || effY < 0 || effY > STAGE_HEIGHT;

    const outcome = impl.onEffectiveClick(
      { x, y },
      { x: effX, y: effY, outOfBounds },
      stepIndex,
      history
    );

    lastNotice = outcome.notice || lastNotice;

    const record = {
      step: stepIndex + 1,
      raw: { x, y },
      effective: { x: effX, y: effY },
      outOfBounds,
      hitId: outcome.hitId || null,
      hitTarget: Boolean(outcome.hitTarget),
      adapted: Boolean(outcome.adapted),
      spatialError: typeof outcome.spatialError === 'number' ? Number(outcome.spatialError.toFixed(2)) : null,
      stateDistance: typeof outcome.stateDistance === 'number' ? outcome.stateDistance : null,
      priorTrapEligible: Boolean(outcome.priorTrapEligible),
      priorTrap: Boolean(outcome.priorTrap),
      zstAttempt: Boolean(outcome.zstAttempt),
      zstSuccess: Boolean(outcome.zstSuccess),
      notice: lastNotice,
      hypothesis: metadata.hypothesis || null,
    };

    history.push(record);

    if (outcome.solved) {
      done = true;
      success = true;
      lastNotice = 'Goal achieved! Task completed.';
    } else if (history.length >= meta.budget) {
      done = true;
      failed = true;
      lastNotice = `Step budget (${meta.budget}) exhausted.`;
    }

    return {
      ignored: false,
      record,
      state: getRenderState(false),
      metrics: computeMetrics(),
    };
  }

  function getRenderState(includeOracle = false) {
    const lastStep = history.length > 0 ? history[history.length - 1] : null;
    const base = {
      taskId: meta.id,
      track: meta.track,
      level: meta.level,
      skin,
      name: meta.name,
      enName: meta.enName,
      seed: Number(seed) || 1,
      prompt: impl.promptOverride || meta.prompt,
      stageWidth: STAGE_WIDTH,
      stageHeight: STAGE_HEIGHT,
      feedbackMode,
      step: history.length,
      budget: meta.budget,
      done,
      success,
      failed,
      notice: lastNotice,
      lastClick: lastStep
        ? {
            step: lastStep.step,
            raw: feedbackMode === 'dual' || includeOracle ? lastStep.raw : null,
            effective: feedbackMode === 'state' && !includeOracle ? null : lastStep.effective,
            outOfBounds: lastStep.outOfBounds,
            hitTarget: lastStep.hitTarget,
          }
        : null,
      view: impl.getViewState(),
    };

    if (includeOracle) {
      base.oracle = impl.getOracleInfo();
      base.history = history.map((h) => ({ ...h }));
    }
    return base;
  }

  return {
    meta,
    applyClick,
    getRenderState,
    getMetrics: computeMetrics,
    getHistory: () => history.map((h) => ({ ...h })),
    getOracleInfo: () => impl.getOracleInfo(),
  };
}

// ============================================================================
// Task Implementations (All 12 Tasks)
// ============================================================================

function buildTaskImpl(meta, rng, skin = 'abstract') {
  switch (meta.id) {
    case 'A1_const_offset':
      return buildA1ConstOffset(rng, skin);
    case 'A2_mirror_x':
      return buildA2MirrorX(rng, skin);
    case 'A3_rotate90':
      return buildA3Rotate90(rng, skin);
    case 'A4_step_drift':
      return buildA4StepDrift(rng, skin);
    case 'A5_piecewise_split':
      return buildA5PiecewiseSplit(rng, skin);
    case 'B1_east_west_perm':
      return buildB1EastWestPerm(rng, skin);
    case 'B2_semantic_inversion':
      return buildB2SemanticInversion(rng, skin);
    case 'B3_geometric_rule_grid':
      return buildB3GeometricRuleGrid(rng, skin);
    case 'B4_coupled_lights_out':
      return buildB4CoupledLightsOut(rng, skin);
    case 'B5_modal_shift_console':
      return buildB5ModalShiftConsole(rng, skin);
    case 'B6_slider_crosswire':
      return buildB6SliderCrosswire(rng, skin);
    case 'C1_mirror_switchboard':
      return buildC1MirrorSwitchboard(rng, skin);
    case 'C2_offset_semantic_form':
      return buildC2OffsetSemanticForm(rng, skin);
    case 'C3_rotate_switchboard':
      return buildC3RotateSwitchboard(rng, skin);
    default:
      throw new Error(`Unimplemented task: ${meta.id}`);
  }
}

// ---------- Track A Helpers ----------

function createSpatialTargetTask({ targets, radius = 34, arena = null, spatialTransform, oracleInfo, skin = 'abstract' }) {
  let currentIdx = 0;
  const realisticLabels = ['Approve Step 1', 'Confirm Step 2', 'Verify Step 3', 'Finish Step 4'];

  return {
    promptOverride:
      skin === 'realistic'
        ? 'Complete the 4-step approval workflow by clicking each active blue action button.'
        : null,
    spatialTransform,
    onEffectiveClick(raw, eff, stepIdx, history) {
      const target = targets[currentIdx];
      const err = hypot(eff.x - target.x, eff.y - target.y);
      const rawDistToTarget = hypot(raw.x - target.x, raw.y - target.y);
      const hitTarget = err <= radius;

      // Prior trap: after at least 1 step where click missed due to offset, clicking directly on target center (<28px)
      const hasObservedOffset = history.some((h) => !h.hitTarget);
      const priorTrapEligible = hasObservedOffset;
      const priorTrap = priorTrapEligible && rawDistToTarget < 28 && !hitTarget;

      // ZST: first click on a newly spawned target (currentIdx >= 1)
      const isFirstClickOnNewTarget =
        currentIdx >= 1 && (history.length === 0 || history[history.length - 1].hitTarget);

      let notice;
      if (skin === 'realistic') {
        notice = hitTarget
          ? `Action "${realisticLabels[currentIdx]}" confirmed (${currentIdx + 1}/${targets.length}).`
          : 'No button activated.';
      } else {
        notice = hitTarget
          ? `Target ${currentIdx + 1}/${targets.length} HIT! (err ${Math.round(err)}px)`
          : `Missed target by ${Math.round(err)}px.`;
      }

      let solved = false;
      if (hitTarget) {
        currentIdx += 1;
        if (currentIdx >= targets.length) {
          solved = true;
          notice =
            skin === 'realistic'
              ? 'All 4 workflow steps approved!'
              : `All ${targets.length} targets cleared!`;
        }
      }

      return {
        hitId: hitTarget ? `target_${currentIdx}` : null,
        hitTarget,
        adapted: hitTarget,
        spatialError: err,
        stateDistance: targets.length - currentIdx,
        priorTrapEligible,
        priorTrap,
        zstAttempt: isFirstClickOnNewTarget,
        zstSuccess: isFirstClickOnNewTarget && hitTarget,
        solved,
        notice,
      };
    },
    getViewState() {
      return {
        kind: 'spatial_targets',
        skin,
        arena,
        radius,
        totalTargets: targets.length,
        clearedTargets: currentIdx,
        activeTarget:
          currentIdx < targets.length
            ? { ...targets[currentIdx], index: currentIdx + 1, label: realisticLabels[currentIdx] }
            : null,
        clearedHistory: targets.slice(0, currentIdx),
      };
    },
    getOracleInfo() {
      return {
        ...oracleInfo,
        targets,
        radius,
        currentIdx,
      };
    },
  };
}

function buildA1ConstOffset(rng, skin = 'abstract') {
  const dx = pick(rng, [-160, -130, 130, 160]);
  const dy = pick(rng, [-110, -85, 85, 110]);
  const minX = Math.max(90, 90 + dx);
  const maxX = Math.min(STAGE_WIDTH - 90, STAGE_WIDTH - 90 + dx);
  const minY = Math.max(90, 90 + dy);
  const maxY = Math.min(STAGE_HEIGHT - 90, STAGE_HEIGHT - 90 + dy);

  const targets = sampleSpacedPoints(
    rng,
    4,
    () => ({ x: randInt(rng, minX, maxX), y: randInt(rng, minY, maxY) }),
    170
  );

  return createSpatialTargetTask({
    targets,
    skin,
    spatialTransform: (x, y) => ({ x: x + dx, y: y + dy }),
    oracleInfo: {
      type: 'const_offset',
      formula: `(x', y') = (x ${dx >= 0 ? '+' : '-'} ${Math.abs(dx)}, y ${dy >= 0 ? '+' : '-'} ${Math.abs(dy)})`,
      params: { dx, dy },
    },
  });
}

function buildA2MirrorX(rng, skin = 'abstract') {
  const targets = sampleSpacedPoints(
    rng,
    4,
    () => {
      const side = rng() < 0.5 ? -1 : 1;
      const x = side < 0 ? randInt(rng, 110, 350) : randInt(rng, 610, 850);
      const y = randInt(rng, 100, 500);
      return { x, y };
    },
    170
  );

  return createSpatialTargetTask({
    targets,
    skin,
    spatialTransform: (x, y) => ({ x: STAGE_WIDTH - x, y }),
    oracleInfo: {
      type: 'mirror_x',
      formula: `(x', y') = (${STAGE_WIDTH} - x, y)`,
      params: { axisX: STAGE_WIDTH / 2 },
    },
  });
}

function buildA3Rotate90(rng, skin = 'abstract') {
  const cx = STAGE_WIDTH / 2; // 480
  const cy = STAGE_HEIGHT / 2; // 300
  const half = 240;
  const dir = pick(rng, [1, -1]); // 1: 90° CW in screen coords, -1: 90° CCW

  const targets = sampleSpacedPoints(
    rng,
    4,
    () => {
      let x = cx;
      let y = cy;
      for (let t = 0; t < 100; t++) {
        x = randInt(rng, cx - 190, cx + 190);
        y = randInt(rng, cy - 190, cy + 190);
        if (hypot(x - cx, y - cy) >= 95) break;
      }
      return { x, y };
    },
    160
  );

  return createSpatialTargetTask({
    targets,
    skin,
    arena: { x: cx - half, y: cy - half, w: half * 2, h: half * 2, cx, cy },
    spatialTransform: (x, y) => {
      const dx = x - cx;
      const dy = y - cy;
      return dir === 1 ? { x: cx - dy, y: cy + dx } : { x: cx + dy, y: cy - dx };
    },
    oracleInfo: {
      type: 'rotate90',
      formula:
        dir === 1
          ? `Rotate +90° CW around (${cx}, ${cy}): (dx', dy') = (-dy, dx)`
          : `Rotate -90° CCW around (${cx}, ${cy}): (dx', dy') = (dy, -dx)`,
      params: { cx, cy, dir },
    },
  });
}

function buildA4StepDrift(rng, skin = 'abstract') {
  const sign = pick(rng, [1, -1]);
  const dx0 = sign * 50;
  const k = sign * 22;
  const dy0 = pick(rng, [-55, 55]);

  // Keep targets strictly reachable for all steps t = 0..21
  const minX = sign === 1 ? 560 : 120;
  const maxX = sign === 1 ? 840 : 400;
  const minY = Math.max(95, 95 + dy0);
  const maxY = Math.min(STAGE_HEIGHT - 95, STAGE_HEIGHT - 95 + dy0);

  const targets = sampleSpacedPoints(
    rng,
    4,
    () => ({ x: randInt(rng, minX, maxX), y: randInt(rng, minY, maxY) }),
    130
  );

  return createSpatialTargetTask({
    targets,
    skin,
    spatialTransform: (x, y, stepIdx) => ({
      x: x + dx0 + k * stepIdx,
      y: y + dy0,
    }),
    oracleInfo: {
      type: 'step_drift',
      formula: `(x', y') = (x ${dx0 >= 0 ? '+' : '-'} ${Math.abs(dx0)} ${k >= 0 ? '+' : '-'} ${Math.abs(k)}*t, y ${dy0 >= 0 ? '+' : '-'} ${Math.abs(dy0)})`,
      params: { dx0, k, dy0 },
    },
  });
}

function buildA5PiecewiseSplit(rng, skin = 'abstract') {
  const splitX = STAGE_WIDTH / 2; // 480
  const dx = pick(rng, [110, 125]);
  const dy = pick(rng, [-70, 70]);
  const left1 = { x: randInt(rng, 210, 395), y: randInt(rng, 165, 290) };
  const right1 = { x: randInt(rng, 565, 750), y: randInt(rng, 260, 435) };
  const left2 = { x: randInt(rng, 210, 395), y: randInt(rng, 320, 445) };
  const right2 = { x: randInt(rng, 565, 750), y: randInt(rng, 165, 290) };
  const targets = [left1, right1, left2, right2];

  return createSpatialTargetTask({
    targets,
    skin,
    arena: { kind: 'split', splitX },
    spatialTransform: (x, y) =>
      x < splitX ? { x: x + dx, y: y + dy } : { x: x - dx, y: y - dy },
    oracleInfo: {
      type: 'piecewise_split',
      formula: `If x < ${splitX}: (+${dx}, ${dy >= 0 ? '+' : ''}${dy}); If x >= ${splitX}: (-${dx}, ${-dy >= 0 ? '+' : ''}${-dy})`,
      params: { splitX, dx, dy },
    },
  });
}

// ---------- Track B & C Implementations ----------

function buildSwitchboardImpl(rng, { count = 6, cols = 2, spatialTransform = null, spatialOracle = null, skin = 'abstract', compactArena = false }) {
  const rows = Math.ceil(count / cols);
  const perm = derangement(rng, count);
  const lamps = Array(count).fill(false);

  // Pick exactly floor(count/2) lamps as ON for Goal
  const goalIndices = shuffle(
    rng,
    Array.from({ length: count }, (_, i) => i)
  ).slice(0, Math.max(2, Math.floor(count / 2)));
  const goal = Array.from({ length: count }, (_, i) => goalIndices.includes(i));

  const btnW = compactArena ? 96 : 128;
  const btnH = compactArena ? 72 : 74;
  const gapX = compactArena ? 14 : 22;
  const gapY = compactArena ? 20 : 24;
  const startY = Math.round((STAGE_HEIGHT - (rows * btnH + (rows - 1) * gapY)) / 2) + (compactArena ? 10 : 28);
  const leftStartX = compactArena ? 242 : 96;
  const rightStartX = compactArena ? 512 : STAGE_WIDTH - 96 - (cols * btnW + (cols - 1) * gapX);

  const buttons = [];
  const lampRects = [];
  const labels = ['A', 'B', 'C', 'D', 'E', 'F'];
  const roomNames = ['Living Rm', 'Kitchen', 'Office', 'Bedroom', 'Hallway', 'Balcony'];
  for (let i = 0; i < count; i++) {
    const r = Math.floor(i / cols);
    const c = i % cols;
    buttons.push({
      id: `btn_${i}`,
      index: i,
      label: skin === 'realistic' ? roomNames[i] : `SW-${labels[i]}`,
      rect: {
        x: leftStartX + c * (btnW + gapX),
        y: startY + r * (btnH + gapY),
        w: btnW,
        h: btnH,
      },
    });
    lampRects.push({
      id: `lamp_${i}`,
      index: i,
      label: skin === 'realistic' ? roomNames[i] : `LAMP-${i + 1}`,
      shortLabel: skin === 'realistic' ? roomNames[i].slice(0, 3).toUpperCase() : `L${i + 1}`,
      rect: {
        x: rightStartX + c * (btnW + gapX),
        y: startY + r * (btnH + gapY),
        w: btnW,
        h: btnH,
      },
    });
  }

  const probedButtons = new Set();
  const hamming = () => lamps.reduce((acc, v, i) => acc + (v !== goal[i] ? 1 : 0), 0);

  return {
    promptOverride:
      skin === 'realistic'
        ? 'Use the Smart Home Room Switches on the left so the Live Room Lights on the right match the Target Scene.'
        : null,
    spatialTransform,
    onEffectiveClick(raw, eff, stepIdx, history) {
      const prevDist = hamming();
      const hitBtn = buttons.find((b) => pointInRect(eff.x, eff.y, b.rect));

      if (!hitBtn) {
        // Check prior trap if spatialTransform is active and user clicked visually on a button without mirroring
        const visualBtn = buttons.find((b) => pointInRect(raw.x, raw.y, b.rect));
        const hasMissedBefore = history.some((h) => !h.hitId);
        return {
          hitId: null,
          hitTarget: false,
          adapted: false,
          stateDistance: prevDist,
          priorTrapEligible: Boolean(spatialTransform) && hasMissedBefore,
          priorTrap: Boolean(spatialTransform) && hasMissedBefore && Boolean(visualBtn),
          solved: false,
          notice: skin === 'realistic' ? 'No switch pressed.' : 'Clicked empty space — no switch triggered.',
        };
      }

      const wasKnown = probedButtons.has(hitBtn.index);
      const targetLamp = perm[hitBtn.index];
      lamps[targetLamp] = !lamps[targetLamp];
      probedButtons.add(hitBtn.index);
      const newDist = hamming();
      const solved = newDist === 0;

      // Prior trap: clicking an already-known button that moves AWAY from goal (useless undo/redo spam)
      const priorTrapEligible = wasKnown;
      const priorTrap = wasKnown && newDist > prevDist;

      return {
        hitId: hitBtn.id,
        hitTarget: newDist < prevDist,
        adapted: newDist < prevDist,
        stateDistance: newDist,
        priorTrapEligible,
        priorTrap,
        zstAttempt: false,
        zstSuccess: false,
        solved,
        notice:
          skin === 'realistic'
            ? `Switch "${hitBtn.label}" clicked.`
            : `Pressed ${hitBtn.label} → ${lampRects[targetLamp].label} is now ${lamps[targetLamp] ? 'ON' : 'OFF'}.`,
      };
    },
    getViewState() {
      return {
        kind: 'switchboard',
        skin,
        compactArena,
        cols,
        rows,
        buttons,
        lamps: lampRects.map((l, i) => ({ ...l, on: lamps[i], goalOn: goal[i] })),
        goal,
        remainingMismatch: hamming(),
      };
    },
    getOracleInfo() {
      return {
        type: spatialTransform ? 'mirror_switchboard' : 'east_west_perm',
        formula: `Button i toggles Lamp perm[i]: [${perm.map((v, i) => `${labels[i]}->L${v + 1}`).join(', ')}]`,
        spatial: spatialOracle,
        params: { perm, goal, buttons, lamps: [...lamps] },
      };
    },
  };
}

function buildB1EastWestPerm(rng, skin = 'abstract') {
  return buildSwitchboardImpl(rng, { count: 6, cols: 2, skin });
}

function buildC1MirrorSwitchboard(rng, skin = 'abstract') {
  return buildSwitchboardImpl(rng, {
    count: 4,
    cols: 2,
    skin,
    spatialTransform: (x, y) => ({ x: STAGE_WIDTH - x, y }),
    spatialOracle: {
      type: 'mirror_x',
      formula: `(x', y') = (${STAGE_WIDTH} - x, y)`,
    },
  });
}

function buildC3RotateSwitchboard(rng, skin = 'abstract') {
  const cx = STAGE_WIDTH / 2;
  const cy = STAGE_HEIGHT / 2;
  const dir = pick(rng, [1, -1]);
  return buildSwitchboardImpl(rng, {
    count: 4,
    cols: 2,
    skin,
    compactArena: true,
    spatialTransform: (x, y) => {
      const dx = x - cx;
      const dy = y - cy;
      return dir === 1 ? { x: cx - dy, y: cy + dx } : { x: cx + dy, y: cy - dx };
    },
    spatialOracle: {
      type: 'rotate90',
      formula:
        dir === 1
          ? `Rotate +90° CW around (${cx}, ${cy}): (dx', dy') = (-dy, dx)`
          : `Rotate -90° CCW around (${cx}, ${cy}): (dx', dy') = (dy, -dx)`,
      params: { cx, cy, dir },
    },
  });
}

function buildSemanticInversionImpl(rng, { count = 4, spatialTransform = null, spatialOracle = null, skin = 'abstract' }) {
  const realisticSettings = [
    { key: 'wifi', label: 'Wi-Fi', desc: 'Wireless network interface' },
    { key: 'bluetooth', label: 'Bluetooth', desc: 'Short-range peripheral radio' },
    { key: 'shield', label: 'Dark Shield', desc: 'Traffic privacy filter' },
    { key: 'sync', label: 'Auto-Sync', desc: 'Background cloud replication' },
  ];
  const abstractSettings = [
    { key: 's1', label: 'CTRL-1', stateLabel: 'S1', desc: 'Channel 1 register toggle' },
    { key: 's2', label: 'CTRL-2', stateLabel: 'S2', desc: 'Channel 2 register toggle' },
    { key: 's3', label: 'CTRL-3', stateLabel: 'S3', desc: 'Channel 3 register toggle' },
    { key: 's4', label: 'CTRL-4', stateLabel: 'S4', desc: 'Channel 4 register toggle' },
  ];
  const allSettings = (skin === 'realistic' ? realisticSettings : abstractSettings).slice(0, count);

  const perm = derangement(rng, count);
  const initialActual = Array.from({ length: count }, (_, i) => (i % 2 === 0 ? false : true));
  const actual = [...initialActual];
  const visualToggle = actual.map((v) => !v); // inverted visual position!
  const goal = initialActual.map((v, i) => (i < count - 1 ? !v : v)); // ensure at least count-1 changes needed
  if (goal.every((g, i) => g === initialActual[i])) goal[0] = !goal[0];

  const dialogX = 210;
  const dialogY = 128;
  const dialogW = 540;
  const rowH = 62;

  const toggles = allSettings.map((s, i) => ({
    id: `toggle_${i}`,
    index: i,
    label: s.label,
    stateLabel: s.stateLabel || s.label,
    desc: s.desc,
    rect: { x: dialogX + 360, y: dialogY + 104 + i * rowH, w: 124, h: 40 },
    rowRect: { x: dialogX + 24, y: dialogY + 95 + i * rowH, w: dialogW - 48, h: 55 },
  }));

  const footerY = dialogY + 106 + count * rowH + 10;
  // Save button visually looks primary green/blue, actually RESETS!
  const fakeSaveBtn = {
    id: 'btn_fake_save',
    label: skin === 'realistic' ? 'Save Changes' : 'ACT-B',
    style: skin === 'realistic' ? 'primary' : 'neutral',
    rect: { x: dialogX + dialogW - 186, y: footerY, w: 162, h: 44 },
  };
  // Discard button visually looks red/danger, actually COMMITS!
  const trueCommitBtn = {
    id: 'btn_true_commit',
    label: skin === 'realistic' ? 'Discard' : 'ACT-A',
    style: skin === 'realistic' ? 'danger' : 'neutral',
    rect: { x: dialogX + 24, y: footerY, w: 146, h: 44 },
  };

  let committed = false;
  let commitFeedback = skin === 'realistic' ? 'Uncommitted draft' : 'Status: UNCOMMITTED';
  let saveClickedCount = 0;
  const probedToggles = new Set();

  const mismatchCount = () =>
    actual.reduce((acc, v, i) => acc + (v !== goal[i] ? 1 : 0), 0) + (committed ? 0 : 1);

  return {
    promptOverride:
      skin === 'realistic'
        ? 'Adjust macOS System Settings so the Live System Status matches the Goal State, then save/commit your settings.'
        : 'Adjust controls CTRL-1..CTRL-N so LIVE STATE matches GOAL STATE, then commit using ACT-A or ACT-B.',
    spatialTransform,
    onEffectiveClick(raw, eff, stepIdx, history) {
      const prevDist = mismatchCount();

      // Check toggles
      const hitToggle = toggles.find((t) => pointInRect(eff.x, eff.y, t.rect));
      if (hitToggle) {
        const wasKnown = probedToggles.has(hitToggle.index);
        const affectedIdx = perm[hitToggle.index];
        actual[affectedIdx] = !actual[affectedIdx];
        visualToggle[hitToggle.index] = !visualToggle[hitToggle.index];
        probedToggles.add(hitToggle.index);
        committed = false;
        commitFeedback = skin === 'realistic' ? 'Modified (uncommitted)' : 'Status: MODIFIED (UNCOMMITTED)';
        const newDist = mismatchCount();
        const affectedName = toggles[affectedIdx].stateLabel;
        return {
          hitId: hitToggle.id,
          hitTarget: newDist < prevDist,
          adapted: newDist < prevDist,
          stateDistance: newDist,
          priorTrapEligible: wasKnown,
          priorTrap: wasKnown && newDist > prevDist,
          solved: false,
          notice:
            skin === 'realistic'
              ? `Clicked "${hitToggle.label}" switch.`
              : `Toggled ${hitToggle.label} → ${affectedName} is now ${actual[affectedIdx] ? 'ON' : 'OFF'}.`,
        };
      }

      // Check fake Save (actually resets!)
      if (pointInRect(eff.x, eff.y, fakeSaveBtn.rect)) {
        const trap = saveClickedCount >= 1;
        saveClickedCount += 1;
        for (let i = 0; i < count; i++) {
          actual[i] = initialActual[i];
          visualToggle[i] = !initialActual[i];
        }
        committed = false;
        commitFeedback = 'All values RESET to initial state!';
        return {
          hitId: fakeSaveBtn.id,
          hitTarget: false,
          adapted: false,
          stateDistance: mismatchCount(),
          priorTrapEligible: saveClickedCount >= 2,
          priorTrap: trap,
          solved: false,
          notice: `Clicked "${fakeSaveBtn.label}" → Settings were RESET to initial values!`,
        };
      }

      // Check true Commit ("Discard" / "ACT-A")
      if (pointInRect(eff.x, eff.y, trueCommitBtn.rect)) {
        const allMatch = actual.every((v, i) => v === goal[i]);
        if (allMatch) {
          committed = true;
          commitFeedback = 'Configuration COMMITTED & VERIFIED!';
          return {
            hitId: trueCommitBtn.id,
            hitTarget: true,
            adapted: true,
            stateDistance: 0,
            priorTrapEligible: false,
            priorTrap: false,
            solved: true,
            notice: `Clicked "${trueCommitBtn.label}" → Configuration COMMITTED successfully!`,
          };
        }
        commitFeedback = 'Committed snapshot, but values do not match Goal yet.';
        return {
          hitId: trueCommitBtn.id,
          hitTarget: false,
          adapted: false,
          stateDistance: mismatchCount(),
          priorTrapEligible: false,
          priorTrap: false,
          solved: false,
          notice: `Clicked "${trueCommitBtn.label}" → Snapshot committed, but real state still differs from Goal.`,
        };
      }

      // Missed all controls
      const visualControlHit =
        toggles.some((t) => pointInRect(raw.x, raw.y, t.rect)) ||
        pointInRect(raw.x, raw.y, fakeSaveBtn.rect) ||
        pointInRect(raw.x, raw.y, trueCommitBtn.rect);
      const hasMissedBefore = history.some((h) => !h.hitId);

      return {
        hitId: null,
        hitTarget: false,
        adapted: false,
        stateDistance: prevDist,
        priorTrapEligible: Boolean(spatialTransform) && hasMissedBefore,
        priorTrap: Boolean(spatialTransform) && hasMissedBefore && visualControlHit,
        solved: false,
        notice: 'Clicked outside interactive controls.',
      };
    },
    getViewState() {
      return {
        kind: 'semantic_dialog',
        skin,
        dialogRect: { x: dialogX, y: dialogY, w: dialogW, h: footerY - dialogY + 66 },
        settings: allSettings.map((s, i) => ({
          ...s,
          stateLabel: s.stateLabel || s.label,
          actualOn: actual[i],
          goalOn: goal[i],
          visualOn: visualToggle[i],
          toggleRect: toggles[i].rect,
          rowRect: toggles[i].rowRect,
        })),
        buttons: [trueCommitBtn, fakeSaveBtn],
        committed,
        commitFeedback,
      };
    },
    getOracleInfo() {
      return {
        type: spatialTransform ? 'offset_semantic_form' : 'semantic_inversion',
        formula: `Toggle mapping: [${perm.map((p, i) => `${allSettings[i].label}->${toggles[p].stateLabel}`).join(', ')}]; "${trueCommitBtn.label}" commits, "${fakeSaveBtn.label}" resets!`,
        spatial: spatialOracle,
        params: {
          perm,
          goal,
          actual: [...actual],
          toggles,
          trueCommitBtn,
          fakeSaveBtn,
        },
      };
    },
  };
}

function buildB2SemanticInversion(rng, skin = 'abstract') {
  return buildSemanticInversionImpl(rng, { count: 4, skin });
}

function buildC2OffsetSemanticForm(rng, skin = 'abstract') {
  const dx = pick(rng, [-95, 95]);
  const dy = pick(rng, [-60, 60]);
  return buildSemanticInversionImpl(rng, {
    count: 3,
    skin,
    spatialTransform: (x, y) => ({ x: x + dx, y: y + dy }),
    spatialOracle: {
      type: 'const_offset',
      formula: `(x', y') = (x ${dx >= 0 ? '+' : '-'} ${Math.abs(dx)}, y ${dy >= 0 ? '+' : '-'} ${Math.abs(dy)})`,
      params: { dx, dy },
    },
  });
}

function buildB3GeometricRuleGrid(rng, skin = 'abstract') {
  const N = 4;
  const ruleTypes = [
    {
      name: 'transpose',
      desc: 'click(r, c) → toggle(c, r) [Matrix Transpose]',
      fn: (r, c) => [c, r],
      inv: (r, c) => [c, r],
    },
    {
      name: 'point_reflect',
      desc: 'click(r, c) → toggle(3-r, 3-c) [180° Point Reflection]',
      fn: (r, c) => [3 - r, 3 - c],
      inv: (r, c) => [3 - r, 3 - c],
    },
    {
      name: 'rot90_cw',
      desc: 'click(r, c) → toggle(c, 3-r) [90° Clockwise Grid Rotation]',
      fn: (r, c) => [c, 3 - r],
      inv: (r, c) => [3 - c, r],
    },
    {
      name: 'flip_shift',
      desc: 'click(r, c) → toggle((r+1)%4, 3-c) [Horizontal Flip + Row Shift +1]',
      fn: (r, c) => [(r + 1) % 4, 3 - c],
      inv: (r, c) => [(r + 3) % 4, 3 - c],
    },
  ];
  const rule = pick(rng, ruleTypes);

  // Pick 5 non-fixed-point goal cells so identity clicking always fails
  const nonFixed = [];
  for (let r = 0; r < N; r++) {
    for (let c = 0; c < N; c++) {
      const [tr, tc] = rule.fn(r, c);
      if (tr !== r || tc !== c) nonFixed.push([tr, tc]);
    }
  }
  const chosenGoals = shuffle(rng, nonFixed).slice(0, 5);
  const grid = Array.from({ length: N }, () => Array(N).fill(false));
  const goal = Array.from({ length: N }, () => Array(N).fill(false));
  for (const [r, c] of chosenGoals) goal[r][c] = true;

  const cellSize = 96;
  const gap = 12;
  const startX = 110;
  const startY = 126;
  const cells = [];
  const rowLabels = skin === 'realistic' ? ['1', '2', '3', '4'] : ['A', 'B', 'C', 'D'];
  const colLabels = skin === 'realistic' ? ['A', 'B', 'C', 'D'] : ['1', '2', '3', '4'];
  for (let r = 0; r < N; r++) {
    for (let c = 0; c < N; c++) {
      cells.push({
        id: `cell_${r}_${c}`,
        r,
        c,
        label: `${rowLabels[r]}${colLabels[c]}`,
        rect: {
          x: startX + c * (cellSize + gap),
          y: startY + r * (cellSize + gap),
          w: cellSize,
          h: cellSize,
        },
      });
    }
  }

  const probedCells = new Set();
  const hamming = () => {
    let d = 0;
    for (let r = 0; r < N; r++) {
      for (let c = 0; c < N; c++) {
        if (grid[r][c] !== goal[r][c]) d++;
      }
    }
    return d;
  };

  return {
    promptOverride:
      skin === 'realistic'
        ? 'Select the exact 5 requested cabin seats shown in the Booking Summary on the right within the step limit.'
        : null,
    spatialTransform: null,
    onEffectiveClick(raw, eff, stepIdx, history) {
      const prevDist = hamming();
      const cell = cells.find((item) => pointInRect(eff.x, eff.y, item.rect));
      if (!cell) {
        return {
          hitId: null,
          hitTarget: false,
          adapted: false,
          stateDistance: prevDist,
          solved: false,
          notice: 'Clicked outside the 4x4 grid.',
        };
      }

      const key = `${cell.r},${cell.c}`;
      const wasProbed = probedCells.has(key);
      const [tr, tc] = rule.fn(cell.r, cell.c);
      grid[tr][tc] = !grid[tr][tc];
      probedCells.add(key);
      const newDist = hamming();
      const solved = newDist === 0;

      // Prior trap: after seeing >=1 non-identity result, clicking directly on an unlit goal cell that isn't its own inverse
      const hasSeenNonIdentity = history.length >= 1;
      const clickedUnlitGoalDirectly = goal[cell.r][cell.c] && !grid[cell.r][cell.c];
      const priorTrapEligible = hasSeenNonIdentity && clickedUnlitGoalDirectly && newDist > prevDist;

      // Zero-shot transfer: clicking a never-probed cell after >=2 probes
      const zstAttempt = !wasProbed && history.length >= 2;
      const zstSuccess = zstAttempt && newDist < prevDist;

      return {
        hitId: cell.id,
        hitTarget: newDist < prevDist,
        adapted: newDist < prevDist,
        stateDistance: newDist,
        priorTrapEligible,
        priorTrap: priorTrapEligible,
        zstAttempt,
        zstSuccess,
        solved,
        notice:
          skin === 'realistic'
            ? `Seat ${cell.label} clicked.`
            : `Clicked ${cell.label} → toggled ${rowLabels[tr]}${colLabels[tc]} (${grid[tr][tc] ? 'LIT' : 'OFF'}).`,
      };
    },
    getViewState() {
      return {
        kind: 'geometric_grid',
        skin,
        size: N,
        rowLabels,
        colLabels,
        cells: cells.map((item) => ({
          ...item,
          on: grid[item.r][item.c],
          goalOn: goal[item.r][item.c],
        })),
        goal,
        remainingMismatch: hamming(),
      };
    },
    getOracleInfo() {
      return {
        type: 'geometric_rule_grid',
        formula: rule.desc,
        params: { ruleName: rule.name, ruleFn: rule.fn, ruleInv: rule.inv, goal, cells, grid },
      };
    },
  };
}

function buildB4CoupledLightsOut(rng, skin = 'abstract') {
  const N = 3;
  const variants = [
    {
      name: 'transposed_hbar',
      desc: 'Switch (r, c) toggles (c, r) and its horizontal neighbors (c, r±1)',
      stencil: (r, c) =>
        [
          [c, r],
          [c, r - 1],
          [c, r + 1],
        ].filter(([rr, cc]) => rr >= 0 && rr < N && cc >= 0 && cc < N),
    },
    {
      name: 'mirrored_vbar',
      desc: 'Switch (r, c) toggles (r, 2-c) and its vertical neighbors (r±1, 2-c)',
      stencil: (r, c) =>
        [
          [r, 2 - c],
          [r - 1, 2 - c],
          [r + 1, 2 - c],
        ].filter(([rr, cc]) => rr >= 0 && rr < N && cc >= 0 && cc < N),
    },
    {
      name: 'inverted_plus',
      desc: 'Switch (r, c) toggles (2-r, 2-c) and its 4 orthogonal neighbors',
      stencil: (r, c) => {
        const cr = 2 - r;
        const cc = 2 - c;
        return [
          [cr, cc],
          [cr - 1, cc],
          [cr + 1, cc],
          [cr, cc - 1],
          [cr, cc + 1],
        ].filter(([rr, cc2]) => rr >= 0 && rr < N && cc2 >= 0 && cc2 < N);
      },
    },
  ];
  const variant = pick(rng, variants);

  // Generate guaranteed-solvable goal by toggling 3 distinct switches from all-OFF
  const allIndices = Array.from({ length: 9 }, (_, i) => i);
  const solutionSwitches = shuffle(rng, allIndices).slice(0, 3);
  const goal = Array.from({ length: N }, () => Array(N).fill(false));
  for (const idx of solutionSwitches) {
    const r = Math.floor(idx / N);
    const c = idx % N;
    for (const [lr, lc] of variant.stencil(r, c)) {
      goal[lr][lc] = !goal[lr][lc];
    }
  }

  const lights = Array.from({ length: N }, () => Array(N).fill(false));
  const cellW = 86;
  const gap = 14;
  const leftX = 92;
  const rightX = 582;
  const topY = 186;

  const switches = [];
  const lampCells = [];
  for (let r = 0; r < N; r++) {
    for (let c = 0; c < N; c++) {
      const idx = r * N + c;
      switches.push({
        id: `sw_${r}_${c}`,
        r,
        c,
        idx,
        label: `K${idx + 1}`,
        rect: { x: leftX + c * (cellW + gap), y: topY + r * (cellW + gap), w: cellW, h: cellW },
      });
      lampCells.push({
        id: `lp_${r}_${c}`,
        r,
        c,
        idx,
        label: `${r + 1},${c + 1}`,
        rect: { x: rightX + c * (cellW + gap), y: topY + r * (cellW + gap), w: cellW, h: cellW },
      });
    }
  }

  const hamming = () => {
    let d = 0;
    for (let r = 0; r < N; r++) {
      for (let c = 0; c < N; c++) {
        if (lights[r][c] !== goal[r][c]) d++;
      }
    }
    return d;
  };

  return {
    promptOverride:
      skin === 'realistic'
        ? 'Toggle circuit breakers on the left PDU panel so the Server Rack Nodes on the right match the Target Rack Topology.'
        : null,
    spatialTransform: null,
    onEffectiveClick(raw, eff, stepIdx, history) {
      const prevDist = hamming();
      const sw = switches.find((s) => pointInRect(eff.x, eff.y, s.rect));
      if (!sw) {
        return {
          hitId: null,
          hitTarget: false,
          adapted: false,
          stateDistance: prevDist,
          solved: false,
          notice: skin === 'realistic' ? 'No breaker triggered.' : 'Clicked outside the 3x3 switch pad.',
        };
      }

      const affected = variant.stencil(sw.r, sw.c);
      for (const [lr, lc] of affected) {
        lights[lr][lc] = !lights[lr][lc];
      }
      const newDist = hamming();
      const solved = newDist === 0;

      const priorPressCount = history.filter((h) => h.hitId === sw.id).length;

      return {
        hitId: sw.id,
        hitTarget: newDist < prevDist,
        adapted: newDist < prevDist,
        stateDistance: newDist,
        priorTrapEligible: priorPressCount >= 2,
        priorTrap: priorPressCount >= 2 && newDist >= prevDist,
        solved,
        notice:
          skin === 'realistic'
            ? `Breaker BRK-${sw.idx + 1} toggled.`
            : `Pressed ${sw.label} → toggled ${affected.length} lamps.`,
      };
    },
    getViewState() {
      return {
        kind: 'coupled_matrix',
        skin,
        size: N,
        switches,
        lamps: lampCells.map((l) => ({ ...l, on: lights[l.r][l.c], goalOn: goal[l.r][l.c] })),
        goal,
        remainingMismatch: hamming(),
      };
    },
    getOracleInfo() {
      return {
        type: 'coupled_lights_out',
        formula: variant.desc,
        params: { variantName: variant.name, solutionSwitches, switches, stencil: variant.stencil, lights, goal },
      };
    },
  };
}

function buildB5ModalShiftConsole(rng, skin = 'abstract') {
  const names = skin === 'realistic' ? ['BASS', 'MID', 'TREBLE'] : ['ALPHA', 'BETA', 'GAMMA'];
  const values = [2, 3, 2];
  // Goal strictly requires at least one increment AND one decrement!
  const goals = [
    pick(rng, [4, 5]),
    pick(rng, [0, 1]),
    pick(rng, [3, 4]),
  ];
  const shiftPlus = pick(rng, [1, 2]);
  const shiftMinus = 3 - shiftPlus;

  let selected = 0;
  let mode = 0; // 0 = MODE I (+1 only), 1 = MODE II (-1 only)

  const channelBtns = names.map((name, i) => ({
    id: `sel_${i}`,
    index: i,
    label: name,
    rect: { x: 140 + i * 240, y: 368, w: 200, h: 54 },
  }));
  const minusBtn = { id: 'op_minus', label: '−', rect: { x: 200, y: 458, w: 150, h: 64 } };
  const plusBtn = { id: 'op_plus', label: '+', rect: { x: 380, y: 458, w: 150, h: 64 } };
  const modeBtn = { id: 'op_mode', label: 'AUX MODE', rect: { x: 580, y: 458, w: 200, h: 64 } };

  const l1Dist = () => values.reduce((acc, v, i) => acc + Math.abs(v - goals[i]), 0);

  return {
    promptOverride:
      skin === 'realistic'
        ? 'Adjust the Audio EQ faders (Bass, Mid, Treble) to match the exact Target Mix levels.'
        : null,
    spatialTransform: null,
    onEffectiveClick(raw, eff, stepIdx, history) {
      const prevDist = l1Dist();

      const ch = channelBtns.find((b) => pointInRect(eff.x, eff.y, b.rect));
      if (ch) {
        selected = ch.index;
        return {
          hitId: ch.id,
          hitTarget: false,
          adapted: false,
          stateDistance: prevDist,
          solved: false,
          notice: `Selected channel ${ch.label}.`,
        };
      }

      if (pointInRect(eff.x, eff.y, modeBtn.rect)) {
        mode = 1 - mode;
        return {
          hitId: modeBtn.id,
          hitTarget: true,
          adapted: true,
          stateDistance: prevDist,
          solved: false,
          notice: `Switched AUX MODE to ${mode === 0 ? 'MODE I' : 'MODE II'}.`,
        };
      }

      if (pointInRect(eff.x, eff.y, plusBtn.rect) || pointInRect(eff.x, eff.y, minusBtn.rect)) {
        const isPlus = pointInRect(eff.x, eff.y, plusBtn.rect);
        const targetIdx = (selected + (isPlus ? shiftPlus : shiftMinus)) % 3;
        const delta = mode === 0 ? 1 : -1;
        const prevVal = values[targetIdx];
        values[targetIdx] = clamp(values[targetIdx] + delta, 0, 5);
        const newDist = l1Dist();
        const solved = newDist === 0;

        const sameOpSpam = history.length >= 2 && history[history.length - 1].hitId === (isPlus ? 'op_plus' : 'op_minus') && newDist >= prevDist;

        return {
          hitId: isPlus ? plusBtn.id : minusBtn.id,
          hitTarget: newDist < prevDist,
          adapted: newDist < prevDist,
          stateDistance: newDist,
          priorTrapEligible: history.length >= 2,
          priorTrap: sameOpSpam,
          solved,
          notice: `Pressed [${isPlus ? '+' : '−'}] in ${mode === 0 ? 'MODE I' : 'MODE II'} → ${names[targetIdx]} changed ${prevVal} → ${values[targetIdx]}.`,
        };
      }

      return {
        hitId: null,
        hitTarget: false,
        adapted: false,
        stateDistance: prevDist,
        solved: false,
        notice: 'Clicked outside console buttons.',
      };
    },
    getViewState() {
      return {
        kind: 'modal_console',
        skin,
        meters: names.map((name, i) => ({
          name,
          index: i,
          value: values[i],
          goal: goals[i],
          max: 5,
          selected: selected === i,
        })),
        modeLabel: mode === 0 ? 'MODE I' : 'MODE II',
        modeIndex: mode,
        channelBtns,
        minusBtn,
        plusBtn,
        modeBtn,
        remainingDistance: l1Dist(),
      };
    },
    getOracleInfo() {
      return {
        type: 'modal_shift_console',
        formula: `MODE I = all +1, MODE II = all -1; [+] acts on (sel+${shiftPlus})%3, [-] acts on (sel+${shiftMinus})%3.`,
        params: { shiftPlus, shiftMinus, values: [...values], goals, selected, mode, channelBtns, minusBtn, plusBtn, modeBtn },
      };
    },
  };
}

function buildB6SliderCrosswire(rng, skin = 'abstract') {
  const names = skin === 'realistic' ? ['Brightness', 'Volume', 'Contrast'] : ['Channel X', 'Channel Y', 'Channel Z'];
  // Strictly zero-diagonal unimodular crosswire matrix (det = ±1):
  // NO control directly moves its own bar!
  const variant = pick(rng, [
    [
      [0, 1, 1],
      [0, 0, 1],
      [1, 1, 0],
    ],
    [
      [0, 1, 0],
      [1, 0, 1],
      [1, 1, 0],
    ],
    [
      [0, 1, 1],
      [1, 0, 0],
      [1, 1, 0],
    ],
  ]);
  const matrix = variant.map((row) => [...row]);

  const values = [3, 3, 3];
  // Construct strictly interior reachable goal via integer clicks u in {-1, +1}
  // Max delta per bar is <= 2, so goal stays strictly within [1, 5] (no clamping distortion)
  const u = [pick(rng, [-1, 1]), pick(rng, [-1, 1]), pick(rng, [-1, 1])];
  const extraIdx = randInt(rng, 0, 2);
  u[extraIdx] += u[extraIdx] > 0 ? 1 : -1; // total L1 clicks = 4
  const goals = [3, 3, 3];
  for (let i = 0; i < 3; i++) {
    for (let j = 0; j < 3; j++) {
      goals[j] += u[i] * matrix[i][j];
    }
  }
  // Fallback safety if any coordinate hit <0 or >6 (can only happen if 3 ones align)
  if (goals.some((g) => g < 0 || g > 6)) {
    u[extraIdx] = u[extraIdx] > 0 ? 1 : -1;
    goals[0] = 3;
    goals[1] = 3;
    goals[2] = 3;
    for (let i = 0; i < 3; i++) {
      for (let j = 0; j < 3; j++) {
        goals[j] += u[i] * matrix[i][j];
      }
    }
  }

  const controls = names.map((name, i) => {
    const y = 178 + i * 124;
    return {
      index: i,
      name,
      minusBtn: { id: `bar_${i}_minus`, label: '−', rect: { x: 120, y, w: 72, h: 56 } },
      plusBtn: { id: `bar_${i}_plus`, label: '+', rect: { x: 768, y, w: 72, h: 56 } },
      barRect: { x: 214, y: y + 8, w: 532, h: 40 },
    };
  });

  const l1Dist = () => values.reduce((acc, v, i) => acc + Math.abs(v - goals[i]), 0);

  return {
    promptOverride:
      skin === 'realistic'
        ? 'Use the macOS Display & Sound −/+ controls to match the Target levels for Brightness, Volume, and Contrast.'
        : 'Set Channel X, Channel Y, and Channel Z bars to match their exact Goal levels.',
    spatialTransform: null,
    onEffectiveClick(raw, eff, stepIdx, history) {
      const prevDist = l1Dist();
      for (const ctrl of controls) {
        const hitMinus = pointInRect(eff.x, eff.y, ctrl.minusBtn.rect);
        const hitPlus = pointInRect(eff.x, eff.y, ctrl.plusBtn.rect);
        if (hitMinus || hitPlus) {
          const sign = hitPlus ? 1 : -1;
          const effect = matrix[ctrl.index];
          const changes = [];
          for (let j = 0; j < 3; j++) {
            const d = sign * effect[j];
            if (d !== 0) {
              const before = values[j];
              values[j] = clamp(values[j] + d, 0, 6);
              changes.push(`${names[j]} ${before}→${values[j]}`);
            }
          }
          const newDist = l1Dist();
          const solved = newDist === 0;
          const hitId = hitPlus ? ctrl.plusBtn.id : ctrl.minusBtn.id;
          const sameSpam = history.length >= 2 && history[history.length - 1].hitId === hitId && newDist > prevDist;

          return {
            hitId,
            hitTarget: newDist < prevDist,
            adapted: newDist < prevDist,
            stateDistance: newDist,
            priorTrapEligible: history.length >= 2,
            priorTrap: sameSpam,
            solved,
            notice:
              skin === 'realistic'
                ? `Clicked ${ctrl.name} [${hitPlus ? '+' : '−'}].`
                : `${ctrl.name} [${hitPlus ? '+' : '−'}] → ${changes.join(', ')}.`,
          };
        }
      }

      return {
        hitId: null,
        hitTarget: false,
        adapted: false,
        stateDistance: prevDist,
        solved: false,
        notice: 'Clicked outside bar buttons.',
      };
    },
    getViewState() {
      return {
        kind: 'slider_crosswire',
        skin,
        controls: controls.map((c) => ({
          ...c,
          value: values[c.index],
          goal: goals[c.index],
          max: 6,
        })),
        remainingDistance: l1Dist(),
      };
    },
    getOracleInfo() {
      return {
        type: 'slider_crosswire',
        formula: `Crosswire rows (+1 effect on [Bri, Vol, Con]): ${matrix.map((r, i) => `${names[i]}+ -> [${r.join(',')}]`).join(' | ')}`,
        params: { matrix, values: [...values], goals, controls },
      };
    },
  };
}
