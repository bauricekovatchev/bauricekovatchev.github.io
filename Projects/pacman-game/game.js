// ============================================================================
// Pac-Man — browser recreation
// Ported from Baurice Kovatchev's original Java/JavaFX Pac-Man (CSCI 0150,
// Brown University). Same maze dimensions, starting coordinates, scatter
// corners, chase offsets, scoring, and timing constants as the Java version;
// ghost pathfinding uses a breadth-first search toward each ghost's target
// square, exactly like the original's BFS-based movement.
// ============================================================================

(function () {
  "use strict";

  // ---------------------------------------------------------------------
  // Constants
  // ---------------------------------------------------------------------
  const DIM = 23;
  const TILE = 24;
  const CANVAS_SIZE = DIM * TILE;

  const TICK_MS = 16; // ~60Hz logic tick, same cadence as the Java GAME_TICK

  const PACMAN_MOVE_TICKS = 10;
  const GHOST_MOVE_TICKS_START = 13;
  const FRIGHTENED_MOVE_TICKS = 16;
  const DEAD_MOVE_TICKS = 6;

  const RELEASE_TICKS = 100; // time between releasing ghosts from the pen
  const SCATTER_TICKS = 7 * 1000 / TICK_MS;
  const CHASE_TICKS = 20 * 1000 / TICK_MS;
  const FRIGHTENED_TICKS = 7 * 1000 / TICK_MS;
  const FLASH_TICKS = 2 * 1000 / TICK_MS;
  const LOOK_TICKS = 8;

  const DOT_POINTS = 10;
  const ENERGIZER_POINTS = 100;
  const GHOST_POINTS = 200;
  const STARTING_LIVES = 3;

  const PACMAN_START = { row: 17, col: 11 };
  const PEN_DOOR = { row: 9, col: 11 };
  const ABOVE_PEN = { row: 8, col: 11 };

  const GHOST_START = [
    { row: 11, col: 11 }, // Blinky
    { row: 10, col: 10 }, // Pinky
    { row: 10, col: 11 }, // Inky
    { row: 10, col: 12 }, // Clyde
  ];

  const GHOST_SCATTER = [
    { row: 1, col: 1 },   // Blinky
    { row: 1, col: 21 },  // Pinky
    { row: 21, col: 1 },  // Inky
    { row: 21, col: 21 }, // Clyde
  ];

  const GHOST_CHASE_OFFSET = [
    { row: 0, col: 0 },   // Blinky -> Pacman directly
    { row: 0, col: 2 },   // Pinky
    { row: -4, col: 0 },  // Inky
    { row: 1, col: -3 },  // Clyde
  ];

  const GHOST_NAMES = ["Blinky", "Pinky", "Inky", "Clyde"];

  const DIR = {
    UP: { row: -1, col: 0, name: "UP" },
    DOWN: { row: 1, col: 0, name: "DOWN" },
    LEFT: { row: 0, col: -1, name: "LEFT" },
    RIGHT: { row: 0, col: 1, name: "RIGHT" },
    NONE: { row: 0, col: 0, name: "NONE" },
  };
  const OPPOSITE = {
    UP: DIR.DOWN, DOWN: DIR.UP, LEFT: DIR.RIGHT, RIGHT: DIR.LEFT, NONE: DIR.NONE,
  };
  // Tie-break order used by the classic arcade AI
  const DECISION_ORDER = [DIR.UP, DIR.LEFT, DIR.DOWN, DIR.RIGHT];

  // ---------------------------------------------------------------------
  // Maze data — 23x23, generated to match the original's dimensions,
  // starting coordinates, scatter corners and ghost-pen layout, and
  // verified fully connected. '#'=wall '.'=dot 'o'=energizer ' '=open floor
  // ---------------------------------------------------------------------
  const MAZE_TEMPLATE = [
    "#######################",
    "#o...................o#",
    "#.###.###.#.#.###.###.#",
    "#.###.###.#.#.###.###.#",
    "#.###.###.#.#.###.###.#",
    "#.....................#",
    "#.###.###.#.#.###.###.#",
    "#.###.###.#.#.###.###.#",
    "#.###.###.# #.###.###.#",
    "#........## ##........#",
    "#.###.####   ####.###.#",
    ".........#   #.........",
    "#.###.###########.###.#",
    "#.....................#",
    "#.###.###.#.#.###.###.#",
    "#.###.###.#.#.###.###.#",
    "#.###.###.#.#.###.###.#",
    "#.......... ..........#",
    "#.###.###.#.#.###.###.#",
    "#.###.###.#.#.###.###.#",
    "#.###.###.#.#.###.###.#",
    "#o...................o#",
    "#######################",
  ];

  // ---------------------------------------------------------------------
  // DOM references
  // ---------------------------------------------------------------------
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");
  canvas.width = CANVAS_SIZE;
  canvas.height = CANVAS_SIZE;

  const scoreEl = document.getElementById("scoreValue");
  const livesEl = document.getElementById("livesValue");
  const statusEl = document.getElementById("statusMsg");
  const overlayEl = document.getElementById("overlay");
  const overlayTitleEl = document.getElementById("overlayTitle");
  const overlayTextEl = document.getElementById("overlayText");
  const restartBtn = document.getElementById("restartBtn");
  const pauseBtn = document.getElementById("pauseBtn");

  // ---------------------------------------------------------------------
  // Image loading
  // ---------------------------------------------------------------------
  const IMG_NAMES = {
    pacman: "images/pacman.png",
    pacmanUp: "images/pacmanUp.png",
    pacmanDown: "images/pacmanDown.png",
    pacmanLeft: "images/pacmanLeft.png",
    pacmanRight: "images/pacmanRight.png",
    blinky1: "images/blinky1.png", blinky2: "images/blinky2.png",
    pinky1: "images/pinky1.png", pinky2: "images/pinky2.png",
    inky1: "images/inky1.png", inky2: "images/inky2.png",
    clyde1: "images/clyde1.png", clyde2: "images/clyde2.png",
    blue1: "images/blue1.png", blue2: "images/blue2.png",
    white1: "images/white1.png", white2: "images/white2.png",
    eyesAngry: "images/eyesAngry.png",
    eyesUp: "images/eyesUp.png",
    eyesDown: "images/eyesDown.png",
    eyesLeft: "images/eyesLeft.png",
    eyesRight: "images/eyesRight.png",
  };
  const images = {};
  let imagesLoaded = 0;
  const totalImages = Object.keys(IMG_NAMES).length;

  function loadImages(onDone) {
    Object.entries(IMG_NAMES).forEach(([key, src]) => {
      const img = new Image();
      img.onload = () => {
        imagesLoaded++;
        if (imagesLoaded === totalImages) onDone();
      };
      img.onerror = () => {
        imagesLoaded++;
        if (imagesLoaded === totalImages) onDone();
      };
      img.src = src;
      images[key] = img;
    });
  }

  const GHOST_BODY_IMAGES = [
    ["blinky1", "blinky2"],
    ["pinky1", "pinky2"],
    ["inky1", "inky2"],
    ["clyde1", "clyde2"],
  ];

  // ---------------------------------------------------------------------
  // Maze helpers
  // ---------------------------------------------------------------------
  let wallGrid, pelletGrid; // pelletGrid: 0 none, 1 dot, 2 energizer
  let totalPellets = 0;

  function buildMaze() {
    wallGrid = [];
    pelletGrid = [];
    totalPellets = 0;
    for (let r = 0; r < DIM; r++) {
      wallGrid.push([]);
      pelletGrid.push([]);
      for (let c = 0; c < DIM; c++) {
        const ch = MAZE_TEMPLATE[r][c];
        wallGrid[r][c] = ch === "#";
        let p = 0;
        if (ch === ".") p = 1;
        else if (ch === "o") p = 2;
        pelletGrid[r][c] = p;
        if (p > 0) totalPellets++;
      }
    }
  }

  function isWall(r, c) {
    if (r < 0 || r >= DIM) return true;
    return wallGrid[r][c];
  }

  function wrapCol(c) {
    if (c < 0) return DIM - 1;
    if (c >= DIM) return 0;
    return c;
  }

  function canEnter(r, c) {
    const nc = wrapCol(c);
    if (r < 0 || r >= DIM) return false;
    return !isWall(r, nc);
  }

  function neighborsOf(r, c) {
    const out = [];
    for (const dir of [DIR.UP, DIR.DOWN, DIR.LEFT, DIR.RIGHT]) {
      const nr = r + dir.row;
      const nc = wrapCol(c + dir.col);
      if (nr >= 0 && nr < DIM && !isWall(nr, nc)) {
        out.push({ row: nr, col: nc, dir });
      }
    }
    return out;
  }

  // BFS distance field from a target square (used for ghost pathfinding)
  function bfsDistanceField(targetRow, targetCol) {
    const dist = [];
    for (let r = 0; r < DIM; r++) dist.push(new Array(DIM).fill(Infinity));
    const tr = Math.max(0, Math.min(DIM - 1, targetRow));
    const tc = wrapCol(Math.max(0, Math.min(DIM - 1, targetCol)));
    if (isWall(tr, tc)) {
      // find nearest open cell via a quick expanding search
      let found = null;
      for (let radius = 1; radius < DIM && !found; radius++) {
        for (let dr = -radius; dr <= radius && !found; dr++) {
          for (let dc = -radius; dc <= radius && !found; dc++) {
            const rr = tr + dr, cc = wrapCol(tc + dc);
            if (rr >= 0 && rr < DIM && !isWall(rr, cc)) found = { row: rr, col: cc };
          }
        }
      }
      if (!found) return dist;
      return bfsDistanceField(found.row, found.col);
    }
    dist[tr][tc] = 0;
    const queue = [[tr, tc]];
    let qi = 0;
    while (qi < queue.length) {
      const [r, c] = queue[qi++];
      const d = dist[r][c];
      for (const n of neighborsOf(r, c)) {
        if (dist[n.row][n.col] > d + 1) {
          dist[n.row][n.col] = d + 1;
          queue.push([n.row, n.col]);
        }
      }
    }
    return dist;
  }

  // ---------------------------------------------------------------------
  // Game state
  // ---------------------------------------------------------------------
  let pacman, ghosts, score, lives, pelletsRemaining;
  let globalMode, modeTimer, frightenedTimer, releaseTimer, lookTimer;
  let ghostMoveTicks;
  let running, paused, gameOver, roundMessage, roundMessageTimer;
  let releaseQueue;

  function newPacman() {
    return {
      row: PACMAN_START.row,
      col: PACMAN_START.col,
      prevRow: PACMAN_START.row,
      prevCol: PACMAN_START.col,
      dir: DIR.NONE,
      desiredDir: DIR.NONE,
      moveCounter: 0,
      mouthOpen: true,
    };
  }

  function newGhost(index) {
    return {
      index,
      row: index === 0 ? ABOVE_PEN.row : GHOST_START[index].row,
      col: index === 0 ? ABOVE_PEN.col : GHOST_START[index].col,
      prevRow: index === 0 ? ABOVE_PEN.row : GHOST_START[index].row,
      prevCol: index === 0 ? ABOVE_PEN.col : GHOST_START[index].col,
      dir: DIR.UP,
      mode: index === 0 ? "scatter" : "inpen",
      moveCounter: 0,
      frameToggle: false,
      flashOn: false,
    };
  }

  function resetPellets() {
    pelletsRemaining = 0;
    for (let r = 0; r < DIM; r++) {
      for (let c = 0; c < DIM; c++) {
        const ch = MAZE_TEMPLATE[r][c];
        let p = 0;
        if (ch === ".") p = 1;
        else if (ch === "o") p = 2;
        pelletGrid[r][c] = p;
        if (p > 0) pelletsRemaining++;
      }
    }
  }

  function resetPositions() {
    pacman = newPacman();
    ghosts = [newGhost(0), newGhost(1), newGhost(2), newGhost(3)];
    releaseQueue = [1, 2, 3];
    releaseTimer = 0;
    globalMode = "scatter";
    modeTimer = 0;
    frightenedTimer = 0;
  }

  function startGame() {
    buildMaze();
    resetPellets();
    resetPositions();
    score = 0;
    lives = STARTING_LIVES;
    ghostMoveTicks = GHOST_MOVE_TICKS_START;
    lookTimer = 0;
    running = true;
    paused = false;
    gameOver = false;
    roundMessage = "Ready!";
    roundMessageTimer = 90;
    updateHUD();
    hideOverlay();
  }

  function updateHUD() {
    scoreEl.textContent = String(score);
    livesEl.textContent = String(lives);
    statusEl.textContent = roundMessage || "";
  }

  function showOverlay(title, text) {
    overlayTitleEl.textContent = title;
    overlayTextEl.textContent = text;
    overlayEl.classList.add("visible");
  }
  function hideOverlay() {
    overlayEl.classList.remove("visible");
  }

  // ---------------------------------------------------------------------
  // Movement helpers
  // ---------------------------------------------------------------------
  function tryMove(entity, dir) {
    if (dir === DIR.NONE) return false;
    return canEnter(entity.row + dir.row, entity.col + dir.col);
  }

  function stepEntity(entity, dir) {
    entity.prevRow = entity.row;
    entity.prevCol = entity.col;
    entity.row = entity.row + dir.row;
    entity.col = wrapCol(entity.col + dir.col);
  }

  // ---------------------------------------------------------------------
  // Pac-Man logic
  // ---------------------------------------------------------------------
  function movePacman() {
    pacman.moveCounter++;
    if (pacman.moveCounter < PACMAN_MOVE_TICKS) return;
    pacman.moveCounter = 0;

    if (tryMove(pacman, pacman.desiredDir)) {
      pacman.dir = pacman.desiredDir;
    }
    if (tryMove(pacman, pacman.dir)) {
      stepEntity(pacman, pacman.dir);
    } else {
      pacman.prevRow = pacman.row;
      pacman.prevCol = pacman.col;
    }

    eatPellet();
    checkCollisions();
  }

  function eatPellet() {
    const p = pelletGrid[pacman.row][pacman.col];
    if (p === 0) return;
    pelletGrid[pacman.row][pacman.col] = 0;
    pelletsRemaining--;

    if (p === 1) {
      score += DOT_POINTS;
    } else if (p === 2) {
      score += ENERGIZER_POINTS;
      frightenAllGhosts();
    }
    updateHUD();

    if (pelletsRemaining <= 0) {
      boardCleared();
    }
  }

  function frightenAllGhosts() {
    frightenedTimer = FRIGHTENED_TICKS;
    for (const g of ghosts) {
      if (g.mode === "scatter" || g.mode === "chase") {
        g.mode = "frightened";
        g.dir = OPPOSITE[g.dir.name];
      }
    }
  }

  function boardCleared() {
    roundMessage = "Board Cleared! Speeding up...";
    roundMessageTimer = 150;
    ghostMoveTicks = Math.max(6, ghostMoveTicks * 0.9);
    resetPellets();
    resetPositions();
    updateHUD();
  }

  // ---------------------------------------------------------------------
  // Ghost logic
  // ---------------------------------------------------------------------
  function ghostTarget(g) {
    if (g.mode === "chase") {
      const off = GHOST_CHASE_OFFSET[g.index];
      return { row: pacman.row + off.row, col: pacman.col + off.col };
    }
    if (g.mode === "scatter") {
      return GHOST_SCATTER[g.index];
    }
    if (g.mode === "dead") {
      return PEN_DOOR;
    }
    return GHOST_SCATTER[g.index];
  }

  function chooseGhostDirection(g) {
    if (g.mode === "frightened") {
      const candidates = DECISION_ORDER.filter(
        (d) => d !== OPPOSITE[g.dir.name] && tryMove(g, d)
      );
      const pool = candidates.length ? candidates : DECISION_ORDER.filter((d) => tryMove(g, d));
      if (!pool.length) return g.dir;
      return pool[Math.floor(Math.random() * pool.length)];
    }

    const target = ghostTarget(g);
    const dist = bfsDistanceField(target.row, target.col);
    let candidates = DECISION_ORDER.filter(
      (d) => d !== OPPOSITE[g.dir.name] && tryMove(g, d)
    );
    if (!candidates.length) {
      candidates = DECISION_ORDER.filter((d) => tryMove(g, d));
    }
    if (!candidates.length) return g.dir;

    let best = candidates[0];
    let bestDist = Infinity;
    for (const d of candidates) {
      const nr = g.row + d.row;
      const nc = wrapCol(g.col + d.col);
      const dd = dist[nr] ? dist[nr][nc] : Infinity;
      if (dd < bestDist) {
        bestDist = dd;
        best = d;
      }
    }
    return best;
  }

  function moveGhosts() {
    const interval = ghosts.some((g) => g.mode === "dead")
      ? ghostMoveTicks
      : ghostMoveTicks;

    for (const g of ghosts) {
      if (g.mode === "inpen") continue;

      let myInterval = ghostMoveTicks;
      if (g.mode === "frightened") myInterval = FRIGHTENED_MOVE_TICKS;
      if (g.mode === "dead") myInterval = DEAD_MOVE_TICKS;

      g.moveCounter++;
      if (g.moveCounter < myInterval) continue;
      g.moveCounter = 0;

      const dir = chooseGhostDirection(g);
      if (tryMove(g, dir)) {
        g.dir = dir;
        stepEntity(g, dir);
      } else {
        g.prevRow = g.row;
        g.prevCol = g.col;
      }

      if (g.mode === "dead" && g.row === PEN_DOOR.row && g.col === PEN_DOOR.col) {
        sendGhostHome(g);
      }
    }

    releaseQueued();
    checkCollisions();
  }

  function sendGhostHome(g) {
    g.mode = "inpen";
    g.row = GHOST_START[g.index].row;
    g.col = GHOST_START[g.index].col;
    g.prevRow = g.row;
    g.prevCol = g.col;
    releaseQueue.push(g.index);
  }

  function releaseQueued() {
    if (!releaseQueue.length) return;
    releaseTimer++;
    if (releaseTimer >= RELEASE_TICKS) {
      releaseTimer = 0;
      const idx = releaseQueue.shift();
      const g = ghosts[idx];
      g.row = PEN_DOOR.row;
      g.col = PEN_DOOR.col;
      g.prevRow = g.row;
      g.prevCol = g.col;
      g.mode = globalMode;
      g.dir = DIR.UP;
    }
  }

  function updateGlobalMode() {
    if (frightenedTimer > 0) return;
    modeTimer++;
    const limit = globalMode === "scatter" ? SCATTER_TICKS : CHASE_TICKS;
    if (modeTimer >= limit) {
      modeTimer = 0;
      globalMode = globalMode === "scatter" ? "chase" : "scatter";
      for (const g of ghosts) {
        if (g.mode === "scatter" || g.mode === "chase") {
          g.mode = globalMode;
          g.dir = OPPOSITE[g.dir.name];
        }
      }
    }
  }

  function updateFrightened() {
    if (frightenedTimer <= 0) return;
    frightenedTimer--;

    for (const g of ghosts) {
      if (g.mode === "frightened") {
        g.flashOn = frightenedTimer <= FLASH_TICKS && Math.floor(frightenedTimer / 8) % 2 === 0;
      }
    }

    if (frightenedTimer <= 0) {
      for (const g of ghosts) {
        if (g.mode === "frightened") {
          g.mode = globalMode;
          g.dir = OPPOSITE[g.dir.name];
          g.flashOn = false;
        }
      }
    }
  }

  function checkCollisions() {
    for (const g of ghosts) {
      if (g.mode === "inpen" || g.mode === "dead") continue;
      if (g.row === pacman.row && g.col === pacman.col) {
        if (g.mode === "frightened") {
          score += GHOST_POINTS;
          updateHUD();
          g.mode = "dead";
        } else {
          pacmanDies();
        }
        return;
      }
    }
  }

  function pacmanDies() {
    lives--;
    updateHUD();
    if (lives <= 0) {
      gameOver = true;
      running = false;
      roundMessage = "Game Over";
      updateHUD();
      showOverlay("Game Over", "Final score: " + score);
      return;
    }
    roundMessage = "Ouch! Ready!";
    roundMessageTimer = 90;
    resetPositions();
    updateHUD();
  }

  // ---------------------------------------------------------------------
  // Animation (mouth / eye toggles — purely visual)
  // ---------------------------------------------------------------------
  function updateLook() {
    lookTimer++;
    if (lookTimer < LOOK_TICKS) return;
    lookTimer = 0;
    pacman.mouthOpen = !pacman.mouthOpen;
    for (const g of ghosts) g.frameToggle = !g.frameToggle;
  }

  // ---------------------------------------------------------------------
  // Main loop
  // ---------------------------------------------------------------------
  function tick() {
    if (!running) return;
    updateLook();

    if (!paused) {
      movePacman();
      moveGhosts();
      updateGlobalMode();
      updateFrightened();

      if (roundMessageTimer > 0) {
        roundMessageTimer--;
        if (roundMessageTimer === 0) {
          roundMessage = "";
          updateHUD();
        }
      }
    }

    render();
  }

  // ---------------------------------------------------------------------
  // Rendering
  // ---------------------------------------------------------------------
  function lerp(a, b, t) { return a + (b - a) * t; }

  function drawMaze() {
    ctx.fillStyle = "#000000";
    ctx.fillRect(0, 0, CANVAS_SIZE, CANVAS_SIZE);

    for (let r = 0; r < DIM; r++) {
      for (let c = 0; c < DIM; c++) {
        const x = c * TILE, y = r * TILE;
        if (wallGrid[r][c]) {
          ctx.fillStyle = "#1636c7";
          ctx.fillRect(x + 1, y + 1, TILE - 2, TILE - 2);
          ctx.fillStyle = "#3a5cff";
          ctx.fillRect(x + 3, y + 3, TILE - 6, TILE - 6);
        } else {
          const p = pelletGrid[r][c];
          if (p === 1) {
            ctx.fillStyle = "#f5e6c8";
            ctx.beginPath();
            ctx.arc(x + TILE / 2, y + TILE / 2, 2.2, 0, Math.PI * 2);
            ctx.fill();
          } else if (p === 2) {
            const pulse = 4.2 + Math.sin(Date.now() / 180) * 1.2;
            ctx.fillStyle = "#f5e6c8";
            ctx.beginPath();
            ctx.arc(x + TILE / 2, y + TILE / 2, pulse, 0, Math.PI * 2);
            ctx.fill();
          }
        }
      }
    }
  }

  function drawSprite(img, row, col, prevRow, prevCol, extraScale) {
    if (!img || !img.complete) return;
    const t = Math.min(1, pacman.moveCounter / PACMAN_MOVE_TICKS);
    const scale = extraScale || 1;
    const size = TILE * scale;
    const offset = (size - TILE) / 2;
    ctx.drawImage(img, col * TILE - offset, row * TILE - offset, size, size);
  }

  function interpPos(entity, moveCounter, moveTicks) {
    const t = Math.min(1, moveCounter / moveTicks);
    let dr = entity.row - entity.prevRow;
    let dc = entity.col - entity.prevCol;
    // handle tunnel wrap so the sprite doesn't slide across the whole board
    if (dc > 1) dc -= DIM;
    if (dc < -1) dc += DIM;
    const row = entity.prevRow + dr * t;
    const col = entity.prevCol + dc * t;
    return { x: col * TILE, y: row * TILE };
  }

  function drawPacman() {
    const pos = interpPos(pacman, pacman.moveCounter, PACMAN_MOVE_TICKS);
    let img = images.pacman;
    if (pacman.mouthOpen) {
      switch (pacman.dir) {
        case DIR.UP: img = images.pacmanUp; break;
        case DIR.DOWN: img = images.pacmanDown; break;
        case DIR.LEFT: img = images.pacmanLeft; break;
        case DIR.RIGHT: img = images.pacmanRight; break;
        default: img = images.pacman;
      }
    }
    if (img && img.complete && img.naturalWidth > 0) {
      ctx.drawImage(img, pos.x, pos.y, TILE, TILE);
    } else {
      ctx.fillStyle = "#ffe066";
      ctx.beginPath();
      ctx.arc(pos.x + TILE / 2, pos.y + TILE / 2, TILE / 2 - 2, 0.25 * Math.PI, 1.75 * Math.PI);
      ctx.lineTo(pos.x + TILE / 2, pos.y + TILE / 2);
      ctx.fill();
    }
  }

  function drawGhost(g) {
    const interval = g.mode === "frightened" ? FRIGHTENED_MOVE_TICKS : g.mode === "dead" ? DEAD_MOVE_TICKS : ghostMoveTicks;
    const pos = interpPos(g, g.moveCounter, interval);

    if (g.mode !== "dead") {
      let bodyImg;
      if (g.mode === "frightened") {
        const pair = g.flashOn ? ["white1", "white2"] : ["blue1", "blue2"];
        bodyImg = images[g.frameToggle ? pair[0] : pair[1]];
      } else {
        const pair = GHOST_BODY_IMAGES[g.index];
        bodyImg = images[g.frameToggle ? pair[0] : pair[1]];
      }
      if (bodyImg && bodyImg.complete && bodyImg.naturalWidth > 0) {
        ctx.drawImage(bodyImg, pos.x, pos.y, TILE, TILE);
      } else {
        const colors = ["#ff3b3b", "#ff8fd6", "#5cf2ff", "#ffa64d"];
        ctx.fillStyle = g.mode === "frightened" ? "#3d5bff" : colors[g.index];
        ctx.beginPath();
        ctx.arc(pos.x + TILE / 2, pos.y + TILE / 2 - 2, TILE / 2 - 2, Math.PI, 0);
        ctx.lineTo(pos.x + TILE - 2, pos.y + TILE - 2);
        ctx.lineTo(pos.x + 2, pos.y + TILE - 2);
        ctx.fill();
      }
    }

    if (g.mode !== "frightened") {
      let eyeImg;
      if (g.mode === "chase") {
        eyeImg = images.eyesAngry;
      } else {
        switch (g.dir) {
          case DIR.UP: eyeImg = images.eyesUp; break;
          case DIR.DOWN: eyeImg = images.eyesDown; break;
          case DIR.LEFT: eyeImg = images.eyesLeft; break;
          case DIR.RIGHT: eyeImg = images.eyesRight; break;
          default: eyeImg = images.eyesDown;
        }
      }
      if (eyeImg && eyeImg.complete && eyeImg.naturalWidth > 0) {
        ctx.drawImage(eyeImg, pos.x, pos.y, TILE, TILE);
      }
    }
  }

  function render() {
    drawMaze();
    drawPacman();
    for (const g of ghosts) drawGhost(g);

    if (paused && running && !gameOver) {
      ctx.fillStyle = "rgba(0,0,0,0.55)";
      ctx.fillRect(0, 0, CANVAS_SIZE, CANVAS_SIZE);
      ctx.fillStyle = "#bfe7ff";
      ctx.font = "bold 28px Poppins, sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("Paused", CANVAS_SIZE / 2, CANVAS_SIZE / 2);
    }
  }

  // ---------------------------------------------------------------------
  // Input
  // ---------------------------------------------------------------------
  function setDesiredDirection(dir) {
    if (!running || gameOver) return;
    pacman.desiredDir = dir;
  }

  window.addEventListener("keydown", (e) => {
    switch (e.key) {
      case "ArrowUp": case "w": case "W":
        setDesiredDirection(DIR.UP); e.preventDefault(); break;
      case "ArrowDown": case "s": case "S":
        setDesiredDirection(DIR.DOWN); e.preventDefault(); break;
      case "ArrowLeft": case "a": case "A":
        setDesiredDirection(DIR.LEFT); e.preventDefault(); break;
      case "ArrowRight": case "d": case "D":
        setDesiredDirection(DIR.RIGHT); e.preventDefault(); break;
      case "p": case "P":
        togglePause(); break;
      default: break;
    }
  });

  function togglePause() {
    if (!running || gameOver) return;
    paused = !paused;
    pauseBtn.textContent = paused ? "Resume" : "Pause";
  }

  pauseBtn.addEventListener("click", togglePause);
  restartBtn.addEventListener("click", () => {
    startGame();
    pauseBtn.textContent = "Pause";
  });

  document.querySelectorAll("[data-dir]").forEach((btn) => {
    const dirName = btn.getAttribute("data-dir");
    const dir = DIR[dirName];
    const activate = (e) => {
      e.preventDefault();
      setDesiredDirection(dir);
    };
    btn.addEventListener("touchstart", activate, { passive: false });
    btn.addEventListener("mousedown", activate);
  });

  // ---------------------------------------------------------------------
  // Boot
  // ---------------------------------------------------------------------
  loadImages(() => {
    startGame();
    setInterval(tick, TICK_MS);
  });
})();
