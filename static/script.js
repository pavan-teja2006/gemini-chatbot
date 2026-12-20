const chatBox = document.getElementById("chatBox");
const input = document.getElementById("message");
const sendBtn = document.getElementById("sendBtn");
const clearBtn = document.getElementById("clearBtn");

let messages = [];
let loading = false;

function addMessage(text, type) {
    const div = document.createElement("div");

    div.className = "message " + type;
    div.textContent = text;

    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage() {
    const text = input.value.trim();

    if (!text || loading) return;

    loading = true;
    sendBtn.disabled = true;

    document.getElementById("welcome")?.remove();

    addMessage(text, "user");

    messages.push({
        role: "user",
        content: text
    });

    input.value = "";

    const loader = document.createElement("div");
    loader.className = "message bot";
    loader.textContent = "Gemini is thinking...";

    chatBox.appendChild(loader);

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ messages })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Request failed");
        }

        loader.remove();

        addMessage(data.reply, "bot");

        messages.push({
            role: "model",
            content: data.reply
        });

    } catch (error) {
        loader.remove();
        messages.pop();

        addMessage("Error: " + error.message, "bot");

    } finally {
        loading = false;
        sendBtn.disabled = false;
        input.focus();
    }
}

sendBtn.addEventListener("click", sendMessage);

input.addEventListener("keydown", function(event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});

clearBtn.addEventListener("click", function() {
    messages = [];

    chatBox.innerHTML = `
        <div class="welcome" id="welcome">
            <h1>Hello! 👋</h1>
            <p>How can I help you today?</p>
        </div>
    `;
});
