
const API_BASE = "";

function showPage(page) {
    ["home", "studio", "settings"].forEach(id => {
        const element = document.getElementById(id);
        if (element) {
            element.classList.toggle("hidden", id !== page);
        }
    });
}

async function checkServer() {
    const status = document.getElementById("serverStatus");
    status.textContent = "Connecting...";

    try {
        const response = await fetch(`${API_BASE}/health`);
        if (!response.ok) throw new Error("Server unavailable");

        const data = await response.json();
        status.textContent = data.status === "online"
            ? "AIVORA server connected"
            : "Server offline";
    } catch (error) {
        status.textContent = "Connection failed";
    }
}

async function saveSettings() {
    const key = document.getElementById("apiKey").value;
    const status = document.getElementById("settingsStatus");

    if (!key.trim()) {
        status.textContent = "Enter your Gemini API key.";
        return;
    }

    try {
        status.textContent = "Saving...";

        const response = await fetch(`${API_BASE}/api/settings`, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({gemini_api_key: key})
        });

        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Save failed");

        status.textContent = data.message;
        document.getElementById("apiKey").value = "";
    } catch (error) {
        status.textContent = error.message;
    }
}

async function generateScript() {
    const topic = document.getElementById("topic").value;
    const language = document.getElementById("language").value;
    const duration = document.getElementById("duration").value;
    const status = document.getElementById("scriptStatus");

    if (!topic.trim()) {
        status.textContent = "Please enter a video topic.";
        return;
    }

    try {
        status.textContent = "Generating with Gemini AI...";

        const response = await fetch(`${API_BASE}/api/generate-script`, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({topic, language, duration})
        });

        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Generation failed");

        document.getElementById("generatedScript").textContent =
            data.script || "No script returned.";

        status.textContent = "Script generated successfully.";
    } catch (error) {
        status.textContent = error.message;
    }
}

async function uploadAssets() {
    const status = document.getElementById("uploadStatus");

    const assets = [
        ["photo", document.getElementById("photo")?.files[0]],
        ["video", document.getElementById("video")?.files[0]],
        ["voice", document.getElementById("voice")?.files[0]]
    ];

    try {
        status.textContent = "Uploading...";

        for (const [kind, file] of assets) {
            if (!file) continue;

            const form = new FormData();
            form.append("file", file);

            const response = await fetch(`${API_BASE}/api/upload/${kind}`, {
                method: "POST",
                body: form
            });

            const data = await response.json();
            if (!response.ok) throw new Error(data.detail || "Upload failed");
        }

        status.textContent = "Uploads completed.";
    } catch (error) {
        status.textContent = error.message;
    }
}
