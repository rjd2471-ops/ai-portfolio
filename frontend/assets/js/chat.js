import { API_BASE } from "./config.js";
const URL_CHAT = `${API_BASE}/chat`;
let sessionId = null;

document.body.insertAdjacentHTML("beforeend", `
  <button class="chat-open" type="button">Ask about Rajveer</button>
  <section class="chat" aria-label="Portfolio assistant" hidden>
    <div class="chat-head"><strong>Portfolio assistant</strong><button type="button" class="chat-close">Close</button></div>
    <div class="chat-log" aria-live="polite"></div>
    <div class="chat-ideas">
      <button type="button">What projects has he built?</button>
      <button type="button">What are his skills?</button>
      <button type="button">What is he learning now?</button>
    </div>
    <form><input aria-label="Your question" placeholder="Ask a question" maxlength="500" required><button>Send</button></form>
  </section>`);

const panel = document.querySelector(".chat");
const log = panel.querySelector(".chat-log");
const form = panel.querySelector("form");
const input = form.querySelector("input");

function toggle(open) {
  panel.hidden = !open;
  if (open) input.focus();
}

function say(text, who) {
  const p = document.createElement("p");
  p.className = who;
  p.textContent = text;
  log.append(p);
  log.scrollTop = log.scrollHeight;
  return p;
}

async function send(message) {
  if (form.dataset.busy) return;

  form.dataset.busy = "yes";
  say(message, "user");

  const answer = say("Thinking…", "bot");

  try {
    const response = await fetch(URL_CHAT, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        question: message,
        session_id: sessionId
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      console.error("Chat API error:", error);
      throw new Error(response.status);
    }

    const data = await response.json();

    answer.textContent = data.answer;

    // Reuse the session ID for subsequent messages.
    sessionId = data.session_id;

  } catch (error) {
    console.error("Chat request failed:", error);

    answer.textContent =
      "The assistant is unavailable right now. Please see the Projects and Contact pages.";
  }

  delete form.dataset.busy;
  log.scrollTop = log.scrollHeight;
}
form.addEventListener("submit", (e) => {
  e.preventDefault();
  const message = input.value.trim();
  if (!message) return;
  input.value = "";
  send(message);
});
panel.querySelectorAll(".chat-ideas button").forEach((b) => (b.onclick = () => send(b.textContent)));
document.querySelector(".chat-open").onclick = () => toggle(panel.hidden);
panel.querySelector(".chat-close").onclick = () => toggle(false);
document.addEventListener("open-chat", () => toggle(true));
document.addEventListener("keydown", (e) => e.key === "Escape" && toggle(false));
say("Hi! Ask me about Rajveer’s projects, skills or studies.", "bot");