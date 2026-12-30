const grid = document.querySelector("#grid");
const message = document.querySelector("#status");
const position = document.querySelector("#position");
const buttons = [];
const columns = "ABCDE";

function label(text) {
  const span = document.createElement("span");
  span.textContent = text;
  span.setAttribute("aria-hidden", "true");
  grid.append(span);
}

label("");
for (const column of columns) label(column);
for (let row = 1; row <= 5; row++) {
  label(row);
  for (const column of columns) {
    const cell = buttons.length;
    const button = document.createElement("button");
    button.setAttribute("aria-label", column + row);
    button.addEventListener("click", () => sync(cell));
    grid.append(button);
    buttons.push(button);
  }
}

async function sync(cell = null) {
  if (grid.inert) return;
  grid.inert = true;
  const loading = cell === null;
  message.textContent = loading ? "Loading…" : "Saving…";
  try {
    const response = loading ? await fetch("/api/board") : await fetch("/api/move", {
      method: "PUT",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({cell}),
    });
    if (!response.ok) throw new Error();
    const saved = (await response.json()).cell;
    buttons.forEach((button, index) => button.setAttribute("aria-pressed", index === saved));
    position.textContent = saved === null ? "—" : buttons[saved].getAttribute("aria-label");
    message.textContent = saved === null ? "Ready to play" : "Move saved";
  } catch {
    message.textContent = "Couldn’t sync. Reload to try again.";
  } finally {
    grid.inert = false;
  }
}

sync();
