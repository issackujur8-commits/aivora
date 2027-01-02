
const API = "";

function get(id) {
  return document.getElementById(id);
}

function status(id, message) {
  get(id).textContent = message;
}

function previewFile(inputId, previewId, statusId, type) {
  const input = get(inputId);

  input.addEventListener("change", () => {
    const file = input.files[0];
    if (!file) return;

    const url = URL.createObjectURL(file);
    const preview = get(previewId);
    preview.replaceChildren();

    let element;

    if (type === "image") {
      element = document.createElement("img");
      element.alt = "Photo avatar preview";
    } else if (type === "video") {
      element = document.createElement("video");
      element.controls = true;
      element.playsInline = true;
    } else {
      element = document.createElement("audio");
      element.controls = true;
    }

    element.src = url;
    preview.appendChild(element);
    status(statusId, `Selected: ${file.name}`);
  });
}

previewFile("photoFile", "photoPreview", "photoStatus", "image");
previewFile("videoFile", "videoPreview", "videoStatus", "video");
previewFile("voiceFile", "voicePreview", "voiceStatus", "audio");

get("uploadAssetsBtn").addEventListener("click", async () => {
  if (!get("consentCheck").checked) {
    status("uploadStatus", "Please confirm that you have permission to use these assets.");
    return;
  }

  const assets = [
    ["photo", get("photoFile").files[0]],
    ["video", get("videoFile").files[0]],
    ["voice", get("voiceFile").files[0]]
  ].filter(item => item[1]);

  if (!assets.length) {
    status("uploadStatus", "Please select at least one file.");
    return;
  }

  const button = get("uploadAssetsBtn");
  button.disabled = true;

  try {
    for (const [kind, file] of assets) {
      status("uploadStatus", `Uploading ${kind}: ${file.name}`);

      const data = new FormData();
      data.append("file", file);

      const response = await fetch(`${API}/api/upload/${kind}`, {
        method: "POST",
        body: data
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.detail || `Upload failed: ${kind}`);
      }
    }

    status("uploadStatus", "Selected assets uploaded successfully.");
  } catch (error) {
    status("uploadStatus", `Upload error: ${error.message}`);
  } finally {
    button.disabled = false;
  }
});

get("generateScriptBtn").addEventListener("click", async () => {
  const topic = get("scriptTopic").value.trim();

  if (!topic) {
    status("scriptStatus", "Please enter a video topic.");
    return;
  }

  const button = get("generateScriptBtn");
  button.disabled = true;
  status("scriptStatus", "Generating script...");

  try {
    const response = await fetch(`${API}/api/generate-script`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        topic,
        language: get("language").value,
        duration: get("duration").value
      })
    });

    const result = await response.json();

    if (!response.ok) {
      throw new Error(result.detail || "Script generation failed.");
    }

    get("scriptText").value = result.script || "";
    status("scriptStatus", "AI script generated successfully.");
  } catch (error) {
    status("scriptStatus", error.message);
  } finally {
    button.disabled = false;
  }
});

get("generateVideoBtn").addEventListener("click", () => {
  status(
    "generationStatus",
    "Video generation provider is not connected yet. Your settings are ready, but no final video has been generated."
  );

  get("videoResult").textContent =
    "Connect a compatible AI video/avatar provider to enable real video rendering, voice cloning, lip-sync and motion.";
});

get("downloadVideoBtn").addEventListener("click", () => {
  status("generationStatus", "No generated video is available to download.");
});
