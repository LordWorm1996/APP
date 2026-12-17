const API = "REPLACE_WITH_API_URL";

const $ = id => document.getElementById(id);
const message = $("message");
const fileList = $("files");
const showError = error => { message.textContent = error.message; };
const create = (tag, props) => Object.assign(document.createElement(tag), props);

async function getJson(url, failure, options) {
    const response = await fetch(url, options);
    if (!response.ok) throw new Error(failure);
    return response.json();
}

async function loadFiles() {
    try {
        const data = await getJson(`${API}/files`, "Could not load files");
        fileList.replaceChildren();

        data.files.forEach(file => {
            const item = create("li");
            item.append(
                create("strong", { textContent: file.filename }),
                create("p", { textContent: file.description || "", className: "description" }),
                create("button", { textContent: "Download", onclick: () => downloadFile(file.file_id) })
            );
            fileList.appendChild(item);
        });
    } catch (error) {
        showError(error);
    }
}

async function downloadFile(id) {
    try {
        const url = `${API}/download/${encodeURIComponent(id)}`;
        window.location.href = (await getJson(url, "Download request failed")).download_url;
    } catch (error) {
        showError(error);
    }
}

$("uploadForm").onsubmit = async event => {
    event.preventDefault();

    const file = $("file").files[0];
    const description = $("description").value;
    if (!file) return;
    const type = file.type || "application/octet-stream";

    try {
        message.textContent = "Preparing upload...";
        const data = await getJson(`${API}/upload`, "Could not prepare upload", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ filename: file.name, description, content_type: type })
        });

        const upload = await fetch(data.upload_url, {
            method: "PUT",
            headers: { "Content-Type": type },
            body: file
        });
        if (!upload.ok) throw new Error("File upload failed");

        message.textContent = "File uploaded successfully!";
        event.target.reset();
        loadFiles();
    } catch (error) {
        showError(error);
    }
};

$("refresh").onclick = loadFiles;

loadFiles();
