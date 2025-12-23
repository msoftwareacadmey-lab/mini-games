// ---------- Maze Game ----------
const Maze = (() => {
  const canvas = () => document.getElementById("maze");
  const ctx = () => canvas().getContext("2d");

  const size = 13; // grid size
  const cell = 40; // 13*40 = 520 (canvas size)
  let grid = [];
  let player = { x: 1, y: 1 };
  let exit = { x: size - 2, y: size - 2 };
  let score = 0;
  let best = 0;

  const dirs = {
    ArrowUp: [0, -1], ArrowDown: [0, 1], ArrowLeft: [-1, 0], ArrowRight: [1, 0],
    w: [0, -1], s: [0, 1], a: [-1, 0], d: [1, 0],
  };

  function generate() {
    grid = Array.from({ length: size }, (_, y) =>
      Array.from({ length: size }, (_, x) => {
        const border = (x === 0 || y === 0 || x === size-1 || y === size-1);
        if (border) return 1;
        if ((x===1 && y===1) || (x===size-2 && y===size-2)) return 0;
        return Math.random() < 0.28 ? 1 : 0;
      })
    );

    // carve a guaranteed path
    let x = 1, y = 1;
    while (x !== exit.x || y !== exit.y) {
      grid[y][x] = 0;
      if (x < exit.x && (y === exit.y || Math.random() < 0.6)) x++;
      else if (y < exit.y) y++;
      else x++;
    }
    grid[exit.y][exit.x] = 0;

    player = { x: 1, y: 1 };
    score = 0;
    updateScore();
    draw();
  }

  function draw() {
    const c = ctx();
    c.clearRect(0,0,520,520);

    for (let y=0;y<size;y++){
      for (let x=0;x<size;x++){
        const wall = grid[y][x] === 1;
        if (wall) {
          c.fillStyle = "rgba(255,255,255,0.10)";
          c.fillRect(x*cell, y*cell, cell, cell);
        } else {
          c.fillStyle = "rgba(255,255,255,0.03)";
          c.fillRect(x*cell, y*cell, cell, cell);
        }
        c.strokeStyle = "rgba(255,255,255,0.06)";
        c.strokeRect(x*cell+0.5, y*cell+0.5, cell-1, cell-1);
      }
    }

    c.fillStyle = "rgba(45,226,230,0.25)";
    c.fillRect(exit.x*cell, exit.y*cell, cell, cell);
    c.fillStyle = "rgba(45,226,230,0.9)";
    c.font = "bold 18px system-ui";
    c.fillText("🚪", exit.x*cell + 10, exit.y*cell + 26);

    c.fillStyle = "rgba(124,92,255,0.25)";
    c.fillRect(player.x*cell, player.y*cell, cell, cell);
    c.fillStyle = "rgba(124,92,255,0.95)";
    c.fillText("🟢", player.x*cell + 10, player.y*cell + 26);
  }

  function updateScore() {
    const s = document.getElementById("mazeScore");
    const b = document.getElementById("mazeBest");
    if (s) s.textContent = `Оноо: ${score}`;
    if (b) b.textContent = `Best: ${best}`;
  }

  async function loadBest() {
    try {
      const res = await fetch("/maze/best");
      const data = await res.json();
      best = data.best || 0;
      updateScore();
    } catch {}
  }

  async function saveBest() {
    try {
      const res = await fetch("/maze/score", {
        method:"POST",
        headers:{ "Content-Type":"application/json" },
        body: JSON.stringify({ score })
      });
      const data = await res.json();
      best = data.best || best;
      updateScore();
    } catch {}
  }

  function move(dx,dy){
    const nx = player.x + dx;
    const ny = player.y + dy;
    if (grid[ny][nx] === 1) {
      score = Math.max(0, score - 1);
      updateScore();
      return;
    }
    player.x = nx; player.y = ny;
    score += 2;
    updateScore();
    draw();

    if (player.x === exit.x && player.y === exit.y) {
      score += 20;
      updateScore();
      saveBest();
      setTimeout(() => alert(`🎉 Гарлаа! Оноо: ${score}`), 20);
    }
  }

  function onKey(e){
    const k = e.key;
    if (!(k in dirs)) return;
    e.preventDefault();
    const [dx,dy] = dirs[k];
    move(dx,dy);
  }

  function init(){
    const c = canvas();
    if (!c) return;
    loadBest();
    generate();
    window.addEventListener("keydown", onKey, { passive:false });
  }

  return {
    init,
    reset: () => generate(),
    newLevel: () => generate(),
  };
})();

document.addEventListener("DOMContentLoaded", () => {
  if (document.getElementById("maze")) {
    Maze.init();
  }
});
