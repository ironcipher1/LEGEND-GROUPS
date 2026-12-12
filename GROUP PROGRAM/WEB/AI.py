
import os
import base64
import uuid
from pathlib import Path

from flask_socketio import Flask, request, jsonify, send_from_directory, render_template_string
from cv2 import load_dotenv
from openai import OpenAI

# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "generated_images"
IMAGE_DIR.mkdir(exist_ok=True)

load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("OPENAI_API_KEY")

if not API_KEY:
    raise RuntimeError("Add OPENAI_API_KEY to your .env file.")

client = OpenAI(api_key=API_KEY)

TEXT_MODEL = os.getenv("TEXT_MODEL", "gpt-6.2-astra")
IMAGE_MODEL = os.getenv("IMAGE_MODEL", "gpt-image-2.5-flare")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024


# ==========================================
# 2. LEGEND AI PERSONALITY
# ==========================================

AI_INSTRUCTIONS = """
You are LEGEND AI, the intelligent assistant of LEGEND GROUP.

COMMUNITY:
Lincoln 100LV Students.

SLOGAN:
United We Stand, Legends Forever.

YOUR ABILITIES:
- Answer general knowledge questions.
- Explain school subjects.
- Write letters, speeches, messages and announcements.
- Help with HTML, CSS, JavaScript, Python and programming.
- Explain code step by step.
- Help with creative projects and ideas.
- Help users learn new skills.

YOUR PERSONALITY:
- Friendly, intelligent and respectful.
- Use simple explanations when appropriate.
- Use headings and code blocks when helpful.
- Be honest when you do not know something.
- Do not invent facts or pretend to have live internet access.
- Encourage students to understand what they learn.
- Keep content appropriate for students.
"""


# ==========================================
# 3. COMPLETE WEBSITE
# ==========================================

HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>LEGEND GROUP | LEGEND AI</title>

<style>
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    background: #080808;
    color: white;
    font-family: Arial, sans-serif;
}

:root {
    --red: #ed1010;
    --dark: #111;
    --panel: #191919;
}

header {
    background: #101010;
    border-bottom: 2px solid var(--red);
    padding: 20px 6%;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.logo {
    font-size: 24px;
    font-weight: 900;
    letter-spacing: 2px;
}

.logo span {
    color: var(--red);
}

nav {
    display: flex;
    gap: 20px;
}

nav a {
    text-decoration: none;
    color: white;
}

nav a:hover {
    color: var(--red);
}

.hero {
    min-height: 350px;
    padding: 90px 8%;
    background:
        linear-gradient(90deg, #000e, #0009),
        url("/images/hero.jpg") center/cover;
}

.hero h1 {
    font-size: clamp(40px, 8vw, 75px);
    margin-bottom: 15px;
}

.hero h1 span {
    color: var(--red);
}

.hero p {
    color: #ddd;
    line-height: 1.8;
}

section {
    padding: 55px 7%;
}

h2 {
    text-align: center;
    margin-bottom: 25px;
}

h2 span {
    color: var(--red);
}

.description {
    max-width: 700px;
    margin: 0 auto 25px;
    text-align: center;
    color: #bbb;
    line-height: 1.8;
}

.ai-container {
    max-width: 950px;
    margin: auto;
    background: var(--panel);
    border: 1px solid #491010;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 0 25px #ed101020;
}

.ai-header {
    background: #850000;
    padding: 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.ai-header h3 {
    font-size: 22px;
}

.status {
    font-size: 12px;
    color: #eee;
}

.toolbar {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    padding: 15px;
    background: #111;
}

button {
    background: var(--red);
    color: white;
    padding: 11px 15px;
    border: none;
    border-radius: 5px;
    cursor: pointer;
    font-weight: bold;
}

button:hover {
    background: #970000;
}

.toolbar button {
    background: #292929;
}

.toolbar button:hover {
    background: #750000;
}

.messages {
    height: 380px;
    overflow-y: auto;
    padding: 18px;
}

.message {
    padding: 13px;
    margin-bottom: 13px;
    border-radius: 8px;
    line-height: 1.6;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

.ai {
    background: #292929;
    border-left: 3px solid var(--red);
}

.user {
    background: #680000;
    margin-left: 12%;
}

.composer {
    padding: 15px;
    border-top: 1px solid #333;
}

textarea {
    width: 100%;
    height: 100px;
    resize: vertical;
    padding: 14px;
    border-radius: 7px;
    background: #080808;
    color: white;
    border: 1px solid #555;
    outline: none;
}

textarea:focus {
    border-color: var(--red);
}

.actions {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    margin-top: 12px;
}

.actions button {
    flex: 1;
    min-width: 120px;
}

.generated {
    padding: 20px;
    border-top: 1px solid #333;
}

.generated img {
    display: block;
    width: 100%;
    max-width: 600px;
    margin: 15px auto;
    border-radius: 8px;
}

.generated a {
    color: white;
}

.gallery {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 15px;
    margin-top: 20px;
}

.gallery img {
    width: 100%;
    height: 170px;
    object-fit: cover;
    border-radius: 7px;
    border: 1px solid #444;
}

footer {
    text-align: center;
    padding: 35px 15px;
    background: #030303;
    border-top: 2px solid var(--red);
    line-height: 2;
    color: #aaa;
}

footer strong {
    color: var(--red);
}

@media(max-width: 650px) {
    header {
        flex-direction: column;
        gap: 15px;
    }

    nav {
        flex-wrap: wrap;
        justify-content: center;
    }

    .hero {
        padding: 65px 6%;
    }

    section {
        padding: 40px 4%;
    }

    .messages {
        height: 330px;
    }
}
</style>
</head>

<body>

<header>
    <div class="logo">LEGEND<span>GROUP</span></div>

    <nav>
        <a href="#home">Home</a>
        <a href="#assistant">AI Assistant</a>
        <a href="#gallery">AI Gallery</a>
    </nav>
</header>

<section class="hero" id="home">
    <p>LINCOLN 100LV STUDENTS</p>

    <h1>WE ARE <span>LEGENDS.</span></h1>

    <p>
        More than classmates. More than friends.
        One family, one vision, one legacy.
    </p>

    <p><strong>UNITED WE STAND, LEGENDS FOREVER.</strong></p>
</section>

<section id="assistant">

    <h2>MEET <span>LEGEND AI</span></h2>

    <p class="description">
        Your intelligent assistant for questions, school,
        writing, programming and image creation.
    </p>

    <div class="ai-container">

        <div class="ai-header">
            <h3>⚡ LEGEND AI</h3>
            <span class="status">AI ASSISTANT</span>
        </div>

        <div class="toolbar">
            <button onclick="setPrompt('Explain this topic step by step: ')">
                LEARN
            </button>

            <button onclick="setPrompt('Help me write: ')">
                WRITING
            </button>

            <button onclick="setPrompt('Write and explain code for: ')">
                CODING
            </button>

            <button onclick="setPrompt('Explain this in simple English: ')">
                EXPLAIN
            </button>
        </div>

        <div class="messages" id="messages">
            <div class="message ai">
                Welcome to LEGEND AI!

                I can answer questions, help you write,
                explain programming and create images.

                What would you like to do today?
            </div>
        </div>

        <div class="composer">

            <textarea id="question"
                placeholder="Ask LEGEND AI anything..."></textarea>

            <div class="actions">
                <button onclick="sendChat()">SEND</button>
                <button onclick="generateImage()">CREATE IMAGE</button>
                <button onclick="clearChat()">CLEAR CHAT</button>
            </div>

        </div>

        <div class="generated" id="generated"></div>

    </div>
</section>

<section id="gallery">

    <h2>LEGEND AI <span>IMAGE GALLERY</span></h2>

    <p class="description">
        Images created by your LEGEND AI assistant will appear here.
    </p>

    <div class="gallery" id="galleryImages"></div>

</section>

<footer>
    <h2><strong>LEGEND GROUP</strong></h2>
    <p>LINCOLN 100LV STUDENTS</p>
    <p>UNITED WE STAND, LEGENDS FOREVER.</p>
    <p>© <span id="year"></span> LEGEND GROUP</p>
</footer>

<script>

// ======================================
// FRONTEND JAVASCRIPT
// ======================================

const messagesBox = document.getElementById("messages");
const questionBox = document.getElementById("question");

let conversation = [];

document.getElementById("year").textContent =
    new Date().getFullYear();


// Load saved chat history
function loadHistory() {
    try {
        conversation =
            JSON.parse(localStorage.getItem("legendHistory")) || [];

        conversation.forEach(item => {
            addMessage(item.content,
                item.role === "user" ? "user" : "ai");
        });
    } catch {
        conversation = [];
    }
}

function saveHistory() {
    localStorage.setItem(
        "legendHistory",
        JSON.stringify(conversation)
    );
}

function addMessage(text, type) {
    const element = document.createElement("div");
    element.className = "message " + type;
    element.textContent = text;

    messagesBox.appendChild(element);
    messagesBox.scrollTop = messagesBox.scrollHeight;

    return element;
}

function setPrompt(text) {
    questionBox.value = text;
    questionBox.focus();
}


// Send chat to backend
async function sendChat() {

    const message = questionBox.value.trim();

    if (!message) {
        alert("Enter a question first.");
        return;
    }

    conversation.push({
        role: "user",
        content: message
    });

    addMessage(message, "user");
    questionBox.value = "";
    saveHistory();

    const loading = addMessage(
        "LEGEND AI is thinking...",
        "ai"
    );

    try {

        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                messages: conversation.slice(-20)
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "AI request failed.");
        }

        loading.remove();

        conversation.push({
            role: "assistant",
            content: data.reply
        });

        addMessage(data.reply, "ai");
        saveHistory();

    } catch (error) {

        loading.textContent =
            "Connection error: " + error.message;

    }
}


// Generate an image
async function generateImage() {

    const prompt = questionBox.value.trim();

    if (!prompt) {
        alert("Describe the image you want.");
        return;
    }

    questionBox.value = "";

    addMessage("Create image: " + prompt, "user");

    const loading = addMessage(
        "LEGEND AI is creating your image...",
        "ai"
    );

    try {

        const response = await fetch("/api/image", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({prompt})
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Image generation failed.");
        }

        loading.remove();

        const image = document.createElement("img");
        image.src = data.imageUrl;
        image.alt = "LEGEND AI generated image";

        const generated = document.getElementById("generated");
        generated.innerHTML = "<h3>Your generated image</h3>";
        generated.appendChild(image);

        const download = document.createElement("a");
        download.href = data.imageUrl;
        download.download = "legend-ai-image.png";
        download.textContent = "Save image";
        generated.appendChild(download);

        const galleryImage = image.cloneNode();
        document.getElementById("galleryImages")
            .prepend(galleryImage);

        addMessage("Your image has been created!", "ai");

    } catch (error) {

        loading.textContent =
            "Image error: " + error.message;

    }
}


// Clear saved chat
function clearChat() {

    conversation = [];
    localStorage.removeItem("legendHistory");
    messagesBox.innerHTML = "";
    document.getElementById("generated").innerHTML = "";

    addMessage("Welcome back to LEGEND AI! Ask me anything.", "ai");
}


// Send with Enter, new line with Shift+Enter
questionBox.addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendChat();
    }
});

loadHistory();

</script>

</body>
</html>
"""


# ==========================================
# 4. WEBSITE ROUTE
# ==========================================

@app.route("/")
def home():
    return render_template_string(HTML)


# ==========================================
# 5. AI CHAT ROUTE
# ==========================================

@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}
    messages = data.get("messages", [])

    if not isinstance(messages, list) or not messages:
        return jsonify({"error": "No messages supplied."}), 400

    if len(messages) > 20:
        return jsonify({"error": "Too many messages."}), 400

    clean_messages = []

    for item in messages:
        if not isinstance(item, dict):
            continue

        role = item.get("role")
        content = item.get("content")

        if role not in ("user", "assistant"):
            continue

        if not isinstance(content, str) or len(content) > 5000:
            continue

        clean_messages.append({
            "role": role,
            "content": content
        })

    if not clean_messages or clean_messages[-1]["role"] != "user":
        return jsonify({"error": "Please send a valid question."}), 400

    try:

        result = client.responses.create(
            model=TEXT_MODEL,
            instructions=AI_INSTRUCTIONS,
            input=clean_messages
        )

        return jsonify({
            "reply": result.output_text
        })

    except Exception:
        app.logger.exception("Chat API error")

        return jsonify({
            "error": "LEGEND AI could not answer. Check your API access."
        }), 500


# ==========================================
# 6. AI IMAGE GENERATION
# ==========================================

@app.route("/api/image", methods=["POST"])
def image_generation():

    data = request.get_json(silent=True) or {}
    prompt = data.get("prompt", "")

    if not isinstance(prompt, str) or not prompt.strip():
        return jsonify({"error": "Enter an image description."}), 400

    if len(prompt) > 1500:
        return jsonify({"error": "Image description is too long."}), 400

    try:

        result = client.images.generate(
            model=IMAGE_MODEL,
            prompt=(
                "Create a high quality, appropriate image for "
                "LEGEND GROUP, a student friendship community. "
                + prompt
            ),
            size="1024x1024",
            n=1
        )

        image_data = result.data[0].b64_json

        if not image_data:
            raise ValueError("No image data returned.")

        image_bytes = base64.b64decode(image_data)

        filename = f"legend_{uuid.uuid4().hex}.png"

        (IMAGE_DIR / filename).write_bytes(image_bytes)

        return jsonify({
            "imageUrl": "/generated/" + filename
        })

    except Exception:
        app.logger.exception("Image generation error")

        return jsonify({
            "error": "Image generation failed. Check image API access."
        }), 500


# ==========================================
# 7. SERVE GENERATED IMAGES
# ==========================================

@app.route("/generated/<path:filename>")
def generated_image(filename):
    return send_from_directory(IMAGE_DIR, filename)


# ==========================================
# 8. START APPLICATION
# ==========================================

if __name__ == "__main__":

    print("-----------------------------------")
    print("       LEGEND GROUP AI")
    print("       UNITED WE STAND")
    print("-----------------------------------")
    print("Website: http://127.0.0.1:5000")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
