(() => {
  const canvas = document.getElementById("board");
  const ctx = canvas.getContext("2d");
  const scoreEl = document.getElementById("score");
  const statusEl = document.getElementById("status");
  const startBtn = document.getElementById("start");
  const usernameInput = document.getElementById("username");
  const levelSelect = document.getElementById("level");
  let ws = null, state = null;

  startBtn.addEventListener("click", () => {
    if (ws) ws.close();
    const username = usernameInput.value || "Jugador";
    const level = levelSelect.value || 1;
    connect(username, level);
  });

  function connect(username, level) {
    ws = new WebSocket(`ws://${location.host}/ws?username=${username}&level=${level}`);
    statusEl.textContent = "Conectando...";
    ws.onopen = () => statusEl.textContent = "Jugando nivel " + level;
    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      if (msg.type === "state") {
        state = msg.payload;
        render();
      } else if (msg.type === "game_over") {
        statusEl.textContent = "💀 Game Over - Puntos: " + msg.payload.score;
      }
    };
    ws.onclose = () => statusEl.textContent = "Desconectado";
  }

  window.addEventListener("keydown", (e) => {
    const keys = ["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"];
    if (keys.includes(e.key) && ws?.readyState === WebSocket.OPEN) {
      ws.send(e.key);
      e.preventDefault();
    }
  });

  function render() {
    if (!state) return;
    const { board, snake, food, score } = state;
    const cellW = canvas.width / board.width;
    const cellH = canvas.height / board.height;
    ctx.clearRect(0,0,canvas.width,canvas.height);
    ctx.fillStyle = "#f43f5e";
    ctx.fillRect(food.position.x*cellW, food.position.y*cellH, cellW, cellH);
    ctx.fillStyle = "#22d3ee";
    snake.body.forEach(p => ctx.fillRect(p.x*cellW, p.y*cellH, cellW, cellH));
    scoreEl.textContent = score ?? 0;
  }
})();