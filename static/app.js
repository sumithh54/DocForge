/* DocForge PDF — Frontend Application */

const TOOLS = [
    {
        name: "merge",
        label: "Merge PDF",
        description: "Combine multiple PDFs into one",
        icon: "link",
        color: "blue",
        accepts: ".pdf",
        multiple: true,
        options: [],
    },
    {
        name: "split",
        label: "Split PDF",
        description: "Split by page ranges or extract individual pages",
        icon: "cut",
        color: "green",
        accepts: ".pdf",
        multiple: false,
        options: [
            {
                type: "select",
                name: "mode",
                label: "Split Mode",
                options: [
                    { value: "ranges", label: "Custom Page Ranges" },
                    { value: "individual", label: "Extract Each Page (ZIP)" },
                ],
            },
            {
                type: "text",
                name: "ranges",
                label: "Page Ranges",
                placeholder: "e.g. 1-3, 5, 8-10",
                condition: { field: "mode", value: "ranges" },
            },
        ],
    },
    {
        name: "compress",
        label: "Compress PDF",
        description: "Reduce PDF file size with compression presets",
        icon: "compress",
        color: "purple",
        accepts: ".pdf",
        multiple: false,
        options: [
            {
                type: "select",
                name: "preset",
                label: "Compression Preset",
                options: [
                    { value: "low", label: "Low (Maximum compression, smaller size)" },
                    { value: "recommended", label: "Recommended (Balanced quality)" },
                    { value: "extreme", label: "Extreme (Best quality, larger size)" },
                ],
            },
        ],
    },
    {
        name: "pdf-to-jpg",
        label: "PDF to JPG",
        description: "Convert PDF pages to JPG images",
        icon: "image",
        color: "orange",
        accepts: ".pdf",
        multiple: false,
        options: [
            {
                type: "select",
                name: "dpi",
                label: "Resolution",
                options: [
                    { value: 150, label: "150 DPI (Smaller)" },
                    { value: 300, label: "300 DPI (High Quality)" },
                ],
            },
        ],
    },
    {
        name: "jpg-to-pdf",
        label: "JPG to PDF",
        description: "Convert JPG/PNG images to PDF",
        icon: "file-image",
        color: "pink",
        accepts: ".jpg,.jpeg,.png",
        multiple: true,
        options: [
            {
                type: "select",
                name: "orientation",
                label: "Page Orientation",
                options: [
                    { value: "portrait", label: "Portrait" },
                    { value: "landscape", label: "Landscape" },
                ],
            },
            {
                type: "number",
                name: "margin",
                label: "Margin (px)",
                placeholder: "0",
            },
        ],
    },
    {
        name: "word-to-pdf",
        label: "Word to PDF",
        description: "Convert DOC/DOCX to PDF",
        icon: "file-word",
        color: "red",
        accepts: ".doc,.docx,.xls,.xlsx,.ppt,.pptx",
        multiple: false,
        options: [],
    },
    {
        name: "pdf-to-word",
        label: "PDF to Word",
        description: "Convert PDF to editable DOCX",
        icon: "arrow-right-left",
        color: "indigo",
        accepts: ".pdf",
        multiple: false,
        options: [],
    },
    {
        name: "protect",
        label: "Protect & Unlock PDF",
        description: "Add or remove password protection",
        icon: "lock",
        color: "gray",
        accepts: ".pdf",
        multiple: false,
        options: [
            {
                type: "select",
                name: "mode",
                label: "Operation",
                options: [
                    { value: "protect", label: "Protect PDF (Add Password)" },
                    { value: "unlock", label: "Unlock PDF (Remove Password)" },
                ],
            },
            {
                type: "password",
                name: "password",
                label: "Password",
                placeholder: "Enter password",
            },
        ],
    },
];

const COLOR_CLASSES = {
    blue: { bg: "bg-blue-500", text: "text-blue-600", border: "border-blue-500", ring: "ring-blue-500" },
    green: { bg: "bg-green-500", text: "text-green-600", border: "border-green-500", ring: "ring-green-500" },
    purple: { bg: "bg-purple-500", text: "text-purple-600", border: "border-purple-500", ring: "ring-purple-500" },
    orange: { bg: "bg-orange-500", text: "text-orange-600", border: "border-orange-500", ring: "ring-orange-500" },
    pink: { bg: "bg-pink-500", text: "text-pink-600", border: "border-pink-500", ring: "ring-pink-500" },
    red: { bg: "bg-red-500", text: "text-red-600", border: "border-red-500", ring: "ring-red-500" },
    indigo: { bg: "bg-indigo-500", text: "text-indigo-600", border: "border-indigo-500", ring: "ring-indigo-500" },
    gray: { bg: "bg-gray-500", text: "text-gray-600", border: "border-gray-500", ring: "ring-gray-500" },
};

class DocForgeApp {
    constructor() {
        this.currentTool = null;
        this.files = [];
        this.taskId = null;
        this.pollInterval = null;
        this.init();
    }

    init() {
        this.setupRouting();
        window.addEventListener("hashchange", () => this.handleRoute());
    }

    setupRouting() {
        this.handleRoute();
    }

    handleRoute() {
        const hash = window.location.hash || "#/";
        if (hash === "#/" || hash === "") {
            this.showHome();
        } else if (hash.startsWith("#/tool/")) {
            const toolName = hash.split("/")[2];
            const tool = TOOLS.find((t) => t.name === toolName);
            if (tool) {
                this.showTool(tool);
            } else {
                window.location.hash = "#/";
            }
        }
    }

    showHome() {
        document.getElementById("home-view").classList.remove("hidden");
        document.getElementById("tool-view").classList.add("hidden");
        this.renderToolGrid();
        if (this.pollInterval) {
            clearInterval(this.pollInterval);
            this.pollInterval = null;
        }
    }

    renderToolGrid() {
        const grid = document.getElementById("tool-grid");
        grid.innerHTML = "";
        TOOLS.forEach((tool) => {
            const colors = COLOR_CLASSES[tool.color];
            const card = document.createElement("div");
            card.className = `tool-card bg-white rounded-xl shadow-md p-6 cursor-pointer transition-all duration-200 hover:shadow-xl hover:-translate-y-1 border-l-4 ${colors.border}`;
            card.innerHTML = `
                <div class="flex items-center gap-4 mb-3">
                    <div class="w-12 h-12 rounded-lg flex items-center justify-center ${colors.bg.replace("bg-", "bg-")}">
                        <i class="fas fa-${tool.icon} text-white text-xl"></i>
                    </div>
                    <h3 class="text-xl font-bold">${tool.label}</h3>
                </div>
                <p class="text-sm text-gray-600 mb-4">${tool.description}</p>
                <div class="text-xs text-gray-400">Click to start</div>
            `;
            card.addEventListener("click", () => {
                window.location.hash = `#/tool/${tool.name}`;
            });
            grid.appendChild(card);
        });
    }

    showTool(tool) {
        document.getElementById("home-view").classList.add("hidden");
        document.getElementById("tool-view").classList.remove("hidden");

        this.currentTool = tool;
        this.files = [];
        this.taskId = null;

        document.getElementById("tool-title").textContent = tool.label;
        document.getElementById("tool-description").textContent = tool.description;
        document.getElementById("drop-hint").textContent =
            `Supported: ${tool.accepts.replace(/\./g, "").toUpperCase().replace(/,/g, ", ")}`;

        document.getElementById("file-input").accept = tool.accepts;
        document.getElementById("file-input").multiple = tool.multiple;

        this.resetState();
        this.renderOptions(tool);
        this.setupDropZone(tool);
    }

    resetState() {
        document.getElementById("file-list-container").classList.add("hidden");
        document.getElementById("progress-section").classList.add("hidden");
        document.getElementById("results-section").classList.add("hidden");
        document.getElementById("error-message").classList.add("hidden");
        document.getElementById("compression-stats").classList.add("hidden");
        document.getElementById("process-btn").disabled = true;
        document.getElementById("process-btn-text").textContent = "Process";
        document.getElementById("process-spinner").classList.add("hidden");
        document.getElementById("download-btn").classList.add("hidden");
    }

    renderOptions(tool) {
        const container = document.getElementById("tool-options");
        container.innerHTML = "";

        if (tool.options.length === 0) {
            container.innerHTML = `<p class="text-sm text-gray-500">No additional options for this tool.</p>`;
            return;
        }

        tool.options.forEach((opt) => {
            const div = document.createElement("div");
            div.className = "mb-4";

            const label = document.createElement("label");
            label.className = "block text-sm font-medium text-gray-700 mb-1";
            label.textContent = opt.label;
            div.appendChild(label);

            let input;
            if (opt.type === "select") {
                input = document.createElement("select");
                input.className = "w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent";
                input.name = opt.name;
                opt.options.forEach((o) => {
                    const option = document.createElement("option");
                    option.value = o.value;
                    option.textContent = o.label;
                    if (o.value === (opt.default || o.value)) option.selected = true;
                    input.appendChild(option);
                });
            } else if (opt.type === "text") {
                input = document.createElement("input");
                input.type = "text";
                input.className = "w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent";
                input.name = opt.name;
                input.placeholder = opt.placeholder || "";
            } else if (opt.type === "number") {
                input = document.createElement("input");
                input.type = "number";
                input.className = "w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent";
                input.name = opt.name;
                input.placeholder = opt.placeholder || "";
                input.min = "0";
                input.step = "1";
            } else if (opt.type === "password") {
                input = document.createElement("input");
                input.type = "password";
                input.className = "w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent";
                input.name = opt.name;
                input.placeholder = opt.placeholder || "";
            }

            input.dataset.conditionField = opt.condition ? opt.condition.field : "";
            input.dataset.conditionValue = opt.condition ? opt.condition.value : "";

            div.appendChild(input);
            container.appendChild(div);
        });

        this.updateConditionalOptions();
        container.addEventListener("change", () => {
            setTimeout(() => this.updateConditionalOptions(), 0);
        });
    }

    updateConditionalOptions() {
        const container = document.getElementById("tool-options");
        const selects = container.querySelectorAll("select, input");
        const conditions = {};
        selects.forEach((el) => {
            conditions[el.name] = el.value;
        });

        selects.forEach((el) => {
            const condField = el.dataset.conditionField;
            const condValue = el.dataset.conditionValue;
            if (condField && condValue) {
                const parent = el.closest("div");
                if (conditions[condField] === condValue) {
                    parent.style.display = "";
                } else {
                    parent.style.display = "none";
                }
            }
        });
    }

    setupDropZone(tool) {
        const dropZone = document.getElementById("drop-zone");
        const fileInput = document.getElementById("file-input");

        dropZone.addEventListener("click", () => fileInput.click());

        dropZone.addEventListener("dragover", (e) => {
            e.preventDefault();
            dropZone.classList.add("dragover");
        });

        dropZone.addEventListener("dragleave", () => {
            dropZone.classList.remove("dragover");
        });

        dropZone.addEventListener("drop", (e) => {
            e.preventDefault();
            dropZone.classList.remove("dragover");
            const dt = e.dataTransfer;
            this.handleFiles(Array.from(dt.files));
        });

        fileInput.addEventListener("change", (e) => {
            this.handleFiles(Array.from(e.target.files));
        });
    }

    handleFiles(newFiles) {
        const tool = this.currentTool;
        const acceptedTypes = tool.accepts.split(",").map((s) => s.trim().toLowerCase());

        const filtered = newFiles.filter((file) => {
            const ext = "." + file.name.split(".").pop().toLowerCase();
            return acceptedTypes.some((t) => t === ext || t === "." + ext.replace(".", ""));
        });

        if (tool.multiple) {
            this.files = [...this.files, ...filtered];
        } else {
            this.files = filtered.slice(0, 1);
        }

        this.renderFileList();
    }

    renderFileList() {
        const container = document.getElementById("file-list-container");
        const list = document.getElementById("file-list");
        const processBtn = document.getElementById("process-btn");

        if (this.files.length === 0) {
            container.classList.add("hidden");
            processBtn.disabled = true;
            return;
        }

        container.classList.remove("hidden");
        processBtn.disabled = false;

        list.innerHTML = "";
        this.files.forEach((file, index) => {
            const li = document.createElement("li");
            li.className = "flex items-center gap-3 p-3 bg-gray-50 rounded-lg border border-gray-200";
            li.draggable = true;
            li.dataset.index = index;

            li.innerHTML = `
                <div class="drag-handle cursor-move text-gray-400 hover:text-gray-600">
                    <i class="fas fa-grip-lines"></i>
                </div>
                <div class="flex-shrink-0 w-10 h-10 bg-gray-200 rounded-lg flex items-center justify-center overflow-hidden">
                    <i class="fas fa-file text-gray-500"></i>
                </div>
                <div class="flex-1 min-w-0">
                    <p class="font-medium text-sm truncate">${file.name}</p>
                    <p class="text-xs text-gray-500">${this.formatFileSize(file.size)}</p>
                </div>
                <button data-index="${index}" class="remove-btn text-red-500 hover:text-red-700 font-medium text-sm">
                    <i class="fas fa-times"></i>
                </button>
            `;

            li.addEventListener("dragstart", (e) => {
                e.dataTransfer.setData("text/plain", index);
                li.classList.add("opacity-50");
            });
            li.addEventListener("dragend", () => li.classList.remove("opacity-50"));
            li.addEventListener("dragover", (e) => e.preventDefault());
            li.addEventListener("drop", (e) => {
                e.preventDefault();
                const fromIndex = parseInt(e.dataTransfer.getData("text/plain"));
                this.moveFile(fromIndex, index);
            });

            list.appendChild(li);
        });

        list.querySelectorAll(".remove-btn").forEach((btn) => {
            btn.addEventListener("click", (e) => {
                e.stopPropagation();
                const idx = parseInt(btn.dataset.index);
                this.removeFile(idx);
            });
        });
    }

    moveFile(fromIndex, toIndex) {
        const newFiles = [...this.files];
        const [moved] = newFiles.splice(fromIndex, 1);
        newFiles.splice(toIndex, 0, moved);
        this.files = newFiles;
        this.renderFileList();
    }

    removeFile(index) {
        this.files.splice(index, 1);
        this.renderFileList();
    }

    formatFileSize(bytes) {
        if (bytes === 0) return "0 B";
        const k = 1024;
        const sizes = ["B", "KB", "MB", "GB"];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + " " + sizes[i];
    }

    getOptions() {
        const container = document.getElementById("tool-options");
        const inputs = container.querySelectorAll("select, input");
        const options = {};
        inputs.forEach((el) => {
            if (el.type === "checkbox") {
                options[el.name] = el.checked;
            } else if (el.type === "number") {
                options[el.name] = el.value ? parseFloat(el.value) : 0;
            } else {
                options[el.name] = el.value;
            }
        });
        return options;
    }

    async processFiles() {
        if (this.files.length === 0) return;

        const options = this.getOptions();

        if (!options.password && this.currentTool.name === "protect") {
            this.showError("Please enter a password");
            return;
        }
        if (this.currentTool.name === "split" && options.mode === "ranges" && !options.ranges) {
            this.showError("Please enter page ranges");
            return;
        }

        const processBtn = document.getElementById("process-btn");
        const processText = document.getElementById("process-btn-text");
        const spinner = document.getElementById("process-spinner");

        processBtn.disabled = true;
        processText.textContent = "Uploading...";
        spinner.classList.remove("hidden");

        const formData = new FormData();
        this.files.forEach((file) => formData.append("files", file));
        formData.append("options", JSON.stringify(options));

        try {
            const response = await fetch(`/api/tasks/${this.currentTool.name}`, {
                method: "POST",
                body: formData,
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || "Upload failed");
            }

            const result = await response.json();
            this.taskId = result.task_id;

            processText.textContent = "Processing...";
            this.showProgress();
            this.startPolling();
        } catch (error) {
            this.showError(error.message);
            processBtn.disabled = false;
            processText.textContent = "Process";
            spinner.classList.add("hidden");
        }
    }

    showProgress() {
        document.getElementById("progress-section").classList.remove("hidden");
        document.getElementById("results-section").classList.add("hidden");
        document.getElementById("progress-status").textContent = "Queued...";
        document.getElementById("progress-percent").textContent = "0%";
        document.getElementById("progress-bar").className = "h-full bg-blue-600 rounded-full transition-all duration-300 w-1/3";
    }

    startPolling() {
        const progressBar = document.getElementById("progress-bar");
        const progressStatus = document.getElementById("progress-status");
        const progressPercent = document.getElementById("progress-percent");

        let attempts = 0;
        const maxAttempts = 300;

        this.pollInterval = setInterval(async () => {
            attempts++;
            try {
                const response = await fetch(`/api/tasks/${this.taskId}`);
                if (!response.ok) {
                    throw new Error("Failed to fetch task status");
                }
                const task = await response.json();

                if (task.status === "QUEUED") {
                    progressStatus.textContent = "Queued...";
                    progressPercent.textContent = "5%";
                    progressBar.className = "h-full bg-blue-600 rounded-full transition-all duration-300 w-1/4";
                } else if (task.status === "PROCESSING") {
                    progressStatus.textContent = "Processing...";
                    progressPercent.textContent = "50%";
                    progressBar.className = "h-full bg-blue-600 rounded-full transition-all duration-300 w-1/2";
                } else if (task.status === "COMPLETED") {
                    clearInterval(this.pollInterval);
                    progressStatus.textContent = "Completed!";
                    progressPercent.textContent = "100%";
                    progressBar.className = "h-full bg-green-600 rounded-full transition-all duration-300 w-full";
                    this.showResults(task);
                } else if (task.status === "FAILED") {
                    clearInterval(this.pollInterval);
                    this.showError(task.error || "Processing failed");
                }

                if (attempts >= maxAttempts) {
                    clearInterval(this.pollInterval);
                    this.showError("Processing timed out");
                }
            } catch (error) {
                clearInterval(this.pollInterval);
                this.showError(error.message);
            }
        }, 1000);
    }

    showResults(task) {
        document.getElementById("progress-section").classList.add("hidden");
        document.getElementById("results-section").classList.remove("hidden");

        const downloadBtn = document.getElementById("download-btn");
        downloadBtn.href = `/api/tasks/${this.taskId}/download`;
        downloadBtn.classList.remove("hidden");

        if (this.currentTool.name === "compress" && task.original_size && task.output_size) {
            const stats = document.getElementById("compression-stats");
            stats.classList.remove("hidden");
            document.getElementById("stat-original").textContent = this.formatFileSize(task.original_size);
            document.getElementById("stat-compressed").textContent = this.formatFileSize(task.output_size);
            const savings = Math.round(((task.original_size - task.output_size) / task.original_size) * 100);
            document.getElementById("stat-savings").textContent = `${savings}%`;
        }

        document.getElementById("error-message").classList.add("hidden");
    }

    showError(message) {
        document.getElementById("progress-section").classList.add("hidden");
        document.getElementById("results-section").classList.remove("hidden");
        document.getElementById("error-message").classList.remove("hidden");
        document.getElementById("error-text").textContent = message;
        document.getElementById("download-btn").classList.add("hidden");
        document.getElementById("compression-stats").classList.add("hidden");
    }
}

document.addEventListener("DOMContentLoaded", () => {
    const app = new DocForgeApp();

    document.getElementById("process-btn").addEventListener("click", () => {
        app.processFiles();
    });

    document.getElementById("process-another").addEventListener("click", () => {
        app.resetState();
        document.getElementById("file-input").value = "";
        app.files = [];
        app.renderFileList();
    });
});
