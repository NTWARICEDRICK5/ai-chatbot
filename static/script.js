const sessionId = crypto.randomUUID();
const form = document.querySelector("#chat-form");
const input = document.querySelector("#message-input");
const sendButton = document.querySelector("#send-button");
const messages = document.querySelector("#messages");
const status = document.querySelector("#status");

function addMessage(role, text) {
  const message = document.createElement("p");
  message.classList.add("message", role);
  message.textContent = text;
  messages.append(message);
  messages.scrollTop = messages.scrollHeight;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message || sendButton.disabled) return;

  const welcome = messages.querySelector(".welcome");
  if (welcome) welcome.remove();

  addMessage("user", message);
  input.value = "";
  sendButton.disabled = true;
  status.textContent = "Thinking...";

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, message }),
    });
    if (!response.ok) throw new Error("Chat request failed");

    const data = await response.json();
    if (typeof data.reply !== "string") throw new Error("Invalid chat response");
    addMessage("assistant", data.reply);
    status.textContent = "";
  } catch {
    status.textContent = "Sorry, I couldn't reach the model. Please try again.";
  } finally {
    sendButton.disabled = false;
    input.focus();
  }
});
