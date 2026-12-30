
"use strict";

function showPage(page) {
  const pages = ["home", "studio", "settings"];

  pages.forEach((name) => {
    const section = document.getElementById(name);
    if (section) {
      section.classList.toggle("hidden", name !== page);
    }
  });
}

async function checkServer() {
  const status = document.getElementById("serverStatus");
  status.textContent = "Checking server...";

  try {
    const response = await fetch("/health");
    if (!response.ok) throw new Error("Server returned an error");

    const data = await response.json();
    status.textContent = data.status === "online"
      ? "AIVORA server is online."
      : "Server responded, but status is unknown.";
  } catch (error) {
    status.textContent = "Connection failed: " + error.message;
  }
}

async function saveSettings() {
  const status = document.getElementById("settingsStatus");
  const keyInput = document.getElementById("apiKey");
  const apiKey = keyInput.value.trim();

  if (!apiKey) {
    status.textContent =
      "Set GEMINI_API_KEY in your hosting environment instead.";
    return;
  }

  status.textContent = "Sending key to backend...";

  try {
    const response = await fetch("/api/settings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ gemini_api_key: apiKey })
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "Could not save settings");
    }

    status.textContent =
      "Key accepted for this server session. Configure it in hosting settings for persistent use.";
  } catch (error) {
    status.textContent = "Settings error: " + error.message;
  } finally {
    keyInput.value = "";
  }
}

async function generateScript() {
  const topic = document.getElementById("topic").value.trim();
  const language = document.getElementById("language").value;
  const duration = document.getElementById("duration").value;
  const status = document.getElementById("scriptStatus");
  const output = document.getElementById("generatedScript");

  if (!topic) {
    status.textContent = "Please enter a video topic or script.";
    return;
  }

  status.textContent = "Generating your script...";
  output.textContent = "";

  try {
    const response = await fetch("/api/generate-script", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ topic, language, duration })
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Script generation failed");
    }

    output.textContent = data.script || "No script was returned.";
    status.textContent = "Script generation completed.";
  } catch (error) {
    status.textContent = "Error: " + error.message;
  }
}

async function uploadAssets() {
  const status = document.getElementById("uploadStatus");
  const files = [
    { id: "photo", kind: "photo" },
    { id: "video", kind: "video" },
    { id: "voice", kind: "voice" }
  ];

  const selected = files
    .map(item => ({
      ...item,
      file: document.getElementById(item.id).files[0]
    }))
    .filter(item => item.file);

  if (selected.length === 0) {
    status.textContent = "Please select at least one file.";
    return;
  }

  const results = [];

  for (const item of selected) {
    status.textContent = "Uploading " + item.kind + "...";

    try {
      const formData = new FormData();
      formData.append("file", item.file);

      const response = await fetch("/api/upload/" + item.kind, {
        method: "POST",
        body: formData
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Upload failed");
      }

      results.push(item.kind + ": uploaded successfully");
    } catch (error) {
      results.push(item.kind + ": " + error.message);
    }
  }

  status.textContent = results.join(" | ");
}
