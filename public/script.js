
"use strict";

// AIVORA Website Navigation
function showPage(page) {
  ["home", "studio", "settings"].forEach((name) => {
    const section = document.getElementById(name);
    if (section) {
      section.classList.toggle("hidden", name !== page);
    }
  });
}

// Test Backend Connection
async function checkServer() {
  const status = document.getElementById("serverStatus");
  status.textContent = "Checking server...";

  try {
    const response = await fetch("/health");
    if (!response.ok) throw new Error("Server connection failed");

    const data = await response.json();
    status.textContent = data.status === "online"
      ? "AIVORA server is online."
      : "Server responded.";
  } catch (error) {
    status.textContent = "Connection error: " + error.message;
  }
}

// Gemini API Settings
async function saveSettings() {
  const status = document.getElementById("settingsStatus");
  const keyInput = document.getElementById("apiKey");
  const apiKey = keyInput.value.trim();

  if (!apiKey) {
    status.textContent =
      "Configure GEMINI_API_KEY in your hosting environment.";
    return;
  }

  status.textContent = "Connecting to backend...";

  try {
    const response = await fetch("/api/settings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        gemini_api_key: apiKey
      })
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Settings failed");
    }

    status.textContent =
      "Key accepted for this server session.";
  } catch (error) {
    status.textContent = "Settings error: " + error.message;
  } finally {
    keyInput.value = "";
  }
}

// AI Script Generation
async function generateScript() {
  const topic = document.getElementById("topic").value.trim();
  const language = document.getElementById("language").value;
  const duration = document.getElementById("duration").value;
  const status = document.getElementById("scriptStatus");
  const output = document.getElementById("generatedScript");

  if (!topic) {
    status.textContent = "Enter a video topic first.";
    return;
  }

  status.textContent = "Generating script...";
  output.textContent = "";

  try {
    const response = await fetch("/api/generate-script", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ topic, language, duration })
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Generation failed");
    }

    output.textContent = data.script || "No script returned.";
    status.textContent = "Script generated successfully.";
  } catch (error) {
    status.textContent = "Error: " + error.message;
  }
}

// Photo, Video and Voice Upload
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

  if (!selected.length) {
    status.textContent = "Select a file first.";
    return;
  }

  const results = [];

  for (const item of selected) {
    try {
      status.textContent = "Uploading " + item.kind + "...";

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

// AIVORA PWA Service Worker Registration
if ("serviceWorker" in navigator) {
  window.addEventListener("load", async () => {
    try {
      const registration =
        await navigator.serviceWorker.register("/sw.js");

      console.log(
        "AIVORA service worker registered:",
        registration.scope
      );
    } catch (error) {
      console.error(
        "AIVORA service worker registration failed:",
        error
      );
    }
  });
}
