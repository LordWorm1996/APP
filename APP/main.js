
const API = window.APP_CONFIG.API_URL;

const message = document.getElementById("message");
const fileList = document.getElementById("files");


async function loadFiles() {
    try {
        const response = await fetch(`${API}/files`);
        if (!response.ok) throw new Error("Could not load files");

        const data = await response.json();
        fileList.replaceChildren();

        data.files.forEach(file => {
            const item = document.createElement("li");
            const name = document.createElement("strong");
            const description = document.createElement("p");
            const button = document.createElement("button");

            name.textContent = file.filename;
            description.textContent = file.description || "";
            description.className = "description";
            button.textContent = "Download";

            button.onclick = () => downloadFile(file.file_id);

            item.append(name, description, button);
            fileList.appendChild(item);
        });
    } catch (error) {
        message.textContent = error.message;
    }
}


async function downloadFile(id) {
    try {
        const response = await fetch(`${API}/download/${encodeURIComponent(id)}`);
        if (!response.ok) throw new Error("Download request failed");

        const data = await response.json();

        // Browser downloads directly from S3
        window.location.href = data.download_url;
    } catch (error) {
        message.textContent = error.message;
    }
}


document.getElementById("uploadForm").onsubmit = async event => {
    event.preventDefault();

    const file = document.getElementById("file").files[0];
    const description = document.getElementById("description").value;

    if (!file) return;

    try {
        message.textContent = "Preparing upload...";

        const response = await fetch(`${API}/upload`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                filename: file.name,
                description: description,
                content_type: file.type || "application/octet-stream"
            })
        });

        if (!response.ok) throw new Error("Could not prepare upload");

        const data = await response.json();

        const upload = await fetch(data.upload_url, {
            method: "PUT",
            headers: {
                "Content-Type": file.type || "application/octet-stream"
            },
            body: file
        });

        if (!upload.ok) throw new Error("File upload failed");

        message.textContent = "File uploaded successfully!";
        event.target.reset();

        loadFiles();
    } catch (error) {
        message.textContent = error.message;
    }
};


document.getElementById("refresh").onclick = loadFiles;

loadFiles();

window.APP_CONFIG = {
    API_URL: "REPLACE_WITH_API_URL"
};
