/* DocForge PDF — Frontend Application */

const TOOLS = [
    {
        name: "merge",
        label: "Merge PDF",
        description: "Combine multiple PDFs into one",
        whenToUse: "Combine multi-page reports or contracts into a single file for easier sharing.",
        category: "organize",
        outputFormat: ".pdf",
        detailedDescription: "Select two or more PDF files and merge them into a single document. Pages are combined in the order you upload them, and you can reorder files by dragging them in the file list before processing.",
        bestFor: "Combining multi-page reports, contracts, or scanned documents into one file for easier sharing.",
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
        whenToUse: "Extract specific pages from a large document or split a combined PDF back into individual files.",
        category: "organize",
        outputFormat: ".pdf or .zip",
        detailedDescription: "Extract specific page ranges from a PDF, or split a multi-page document into individual single-page PDFs. Choose between custom page ranges or extracting each page as a separate file (delivered as a ZIP archive).",
        bestFor: "Extracting specific pages from a large document or separating a combined PDF back into individual files.",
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
        whenToUse: "Shrink PDFs to meet email attachment limits or form upload size restrictions.",
        category: "optimize",
        outputFormat: ".pdf",
        detailedDescription: "Reduce PDF file size using configurable compression presets. Choose from low (maximum compression), recommended (balanced quality), or extreme (best quality) settings.",
        bestFor: "Shrinking PDFs to meet email attachment limits or form upload size restrictions.",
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
        whenToUse: "Extract images from a PDF or prepare pages for presentation.",
        category: "convert",
        outputFormat: ".zip",
        detailedDescription: "Convert each page of a PDF into a high-quality JPG image. Choose between 150 DPI (smaller) or 300 DPI (high quality). Output is delivered as a ZIP archive containing all images.",
        bestFor: "Extracting images from a PDF or preparing pages for presentation.",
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
        whenToUse: "Combine photos or scans into a single PDF for sharing or archiving.",
        category: "convert",
        outputFormat: ".pdf",
        detailedDescription: "Convert JPG and PNG images into a PDF document. Multiple images can be combined into a single multi-page PDF, with options for page orientation and margins.",
        bestFor: "Combining photos or scans into a single PDF for sharing or archiving.",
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
        whenToUse: "Create shareable, print-ready PDFs from Word documents.",
        category: "convert",
        outputFormat: ".pdf",
        detailedDescription: "Convert Word documents (DOC/DOCX), Excel spreadsheets (XLS/XLSX), and PowerPoint presentations (PPT/PPTX) to PDF format. Preserves layout and formatting.",
        bestFor: "Creating shareable, print-ready PDFs from Word documents.",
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
        whenToUse: "Make PDF content editable in Word or extract text for repurposing.",
        category: "convert",
        outputFormat: ".docx",
        detailedDescription: "Convert PDF documents to editable DOCX format. Ideal for making PDF content editable in Word or extracting text for repurposing.",
        bestFor: "Making PDF content editable in Word or extracting text for repurposing.",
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
        whenToUse: "Secure sensitive documents or regain access to password-protected files.",
        category: "security",
        outputFormat: ".pdf",
        detailedDescription: "Add password protection to PDFs to restrict access, or remove existing passwords to regain access to files.",
        bestFor: "Securing sensitive documents or regaining access to password-protected files.",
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
    {
        name: "rotate",
        label: "Rotate PDF",
        description: "Rotate PDF pages by 90, 180, or 270 degrees",
        whenToUse: "Fix scanned documents that were saved in the wrong orientation.",
        category: "organize",
        outputFormat: ".pdf",
        detailedDescription: "Rotate all pages in a PDF by 90, 180, or 270 degrees clockwise. Perfect for fixing scanned documents that were saved in the wrong orientation.",
        bestFor: "Fixing scanned documents that were saved in the wrong orientation.",
        icon: "rotate-right",
        color: "teal",
        accepts: ".pdf",
        multiple: false,
        options: [
            {
                type: "select",
                name: "angle",
                label: "Rotation Angle",
                options: [
                    { value: 90, label: "90° Clockwise" },
                    { value: 180, label: "180° (Upside Down)" },
                    { value: 270, label: "270° Clockwise (90° CCW)" },
                ],
            },
        ],
    },
    {
        name: "ocr",
        label: "Make PDF Searchable (OCR)",
        description: "Add searchable text layer to scanned PDFs",
        whenToUse: "Make scanned receipts, contracts, or books searchable and selectable.",
        category: "optimize",
        outputFormat: ".pdf",
        detailedDescription: "Add an invisible text layer to scanned PDFs using optical character recognition. Supports 10+ languages and can auto-skip pages that already contain text. Choose 'Fast' mode for 2x speed (200 DPI, no deskew) or 'High Quality' for best accuracy (300 DPI with auto-rotation).",
        bestFor: "Making scanned receipts, contracts, or books searchable and selectable.",
        icon: "search",
        color: "cyan",
        accepts: ".pdf",
        multiple: false,
        options: [
            {
                type: "select",
                name: "language",
                label: "OCR Language",
                options: [
                    { value: "eng", label: "English" },
                    { value: "hin", label: "Hindi" },
                    { value: "eng+hin", label: "English + Hindi" },
                    { value: "fra", label: "French" },
                    { value: "deu", label: "German" },
                    { value: "spa", label: "Spanish" },
                    { value: "chi_sim", label: "Chinese (Simplified)" },
                    { value: "jpn", label: "Japanese" },
                    { value: "kor", label: "Korean" },
                ],
            },
            {
                type: "select",
                name: "ocr_mode",
                label: "OCR Mode",
                options: [
                    { value: "auto", label: "Auto (skip pages with existing text)" },
                    { value: "force", label: "Force OCR (re-scan all pages)" },
                ],
            },
            {
                type: "select",
                name: "speed",
                label: "Processing Speed",
                options: [
                    { value: "fast", label: "Fast (200 DPI, no deskew — ~2x faster)" },
                    { value: "quality", label: "High Quality (300 DPI, deskew + auto-rotate)" },
                ],
            },
        ],
    },
];

const COLOR_CLASSES = {
    blue:   { bg: "bg-blue-500",   text: "text-blue-600",   border: "border-blue-500",   ring: "ring-blue-500" },
    green:  { bg: "bg-green-500",  text: "text-green-600",  border: "border-green-500",  ring: "ring-green-500" },
    purple: { bg: "bg-purple-500", text: "text-purple-600", border: "border-purple-500", ring: "ring-purple-500" },
    orange: { bg: "bg-orange-500", text: "text-orange-600", border: "border-orange-500", ring: "ring-orange-500" },
    pink:   { bg: "bg-pink-500",   text: "text-pink-600",   border: "border-pink-500",   ring: "ring-pink-500" },
    red:    { bg: "bg-red-500",    text: "text-red-600",    border: "border-red-500",    ring: "ring-red-500" },
    indigo: { bg: "bg-indigo-500", text: "text-indigo-600", border: "border-indigo-500", ring: "ring-indigo-500" },
    teal:   { bg: "bg-teal-500",   text: "text-teal-600",   border: "border-teal-500",   ring: "ring-teal-500" },
    gray:   { bg: "bg-gray-500",   text: "text-gray-600",   border: "border-gray-500",   ring: "ring-gray-500" },
    cyan:   { bg: "bg-cyan-500",   text: "text-cyan-600",   border: "border-cyan-500",   ring: "ring-cyan-500" },
};

const CATEGORY_LABELS = {
    organize: "Organize",
    optimize: "Optimize",
    convert: "Convert",
    security: "Security",
};

const RECENT_TOOLS_KEY = "docforge-recent-tools";
const MAX_RECENT_TOOLS = 5;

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
        this.setupSidebar();
        this.setupModal();
        this.setupCategoryFilters();
        this.setupToolSearch();
        this.setupHeroCta();
        window.addEventListener("hashchange", () => this.handleRoute());
    }

    /* ─── Sidebar ────────────────────────────────────────────────────────── */

    setupSidebar() {
        // Clone desktop sidebar nav into mobile drawer
        const desktopNav = document.getElementById("sidebar-nav").innerHTML;
        const mobileNav = document.getElementById("mobile-drawer-nav");
        if (mobileNav) {
            mobileNav.innerHTML = desktopNav;
        }

        // Sidebar toggle (desktop collapse/expand)
        const sidebar = document.getElementById("sidebar");
        const sidebarToggle = document.getElementById("sidebar-toggle");
        if (sidebarToggle) {
            sidebarToggle.addEventListener("click", () => {
                sidebar.classList.toggle("sidebar-collapsed");
                const icon = sidebarToggle.querySelector("i");
                if (sidebar.classList.contains("sidebar-collapsed")) {
                    icon.classList.remove("fa-chevron-left");
                    icon.classList.add("fa-chevron-right");
                } else {
                    icon.classList.remove("fa-chevron-right");
                    icon.classList.add("fa-chevron-left");
                }
            });
        }

        // Mobile drawer open/close
        const mobileMenuBtn = document.getElementById("mobile-menu-btn");
        const mobileDrawer = document.getElementById("mobile-drawer");
        const mobileDrawerOverlay = document.getElementById("mobile-drawer-overlay");
        const closeMobileDrawer = document.getElementById("close-mobile-drawer");

        const openDrawer = () => {
            if (mobileDrawer && mobileDrawerOverlay) {
                mobileDrawer.classList.add("mobile-drawer-open");
                mobileDrawerOverlay.classList.remove("hidden");
            }
        };

        const closeDrawer = () => {
            if (mobileDrawer && mobileDrawerOverlay) {
                mobileDrawer.classList.remove("mobile-drawer-open");
                mobileDrawerOverlay.classList.add("hidden");
            }
        };

        if (mobileMenuBtn) mobileMenuBtn.addEventListener("click", openDrawer);
        if (closeMobileDrawer) closeMobileDrawer.addEventListener("click", closeDrawer);
        if (mobileDrawerOverlay) mobileDrawerOverlay.addEventListener("click", closeDrawer);

        // Close drawer when clicking a nav link (mobile)
        if (mobileDrawer) {
            const allNavLinks = mobileDrawer.querySelectorAll(".sidebar-nav-item, .sidebar-tool-link");
            allNavLinks.forEach((link) => {
                link.addEventListener("click", closeDrawer);
            });
        }

        // Section toggles (desktop + mobile)
        const allSectionToggles = document.querySelectorAll(".sidebar-section-toggle");
        allSectionToggles.forEach((toggle) => {
            // Set initial expanded state (content is visible by default)
            const section = toggle.closest(".sidebar-section");
            const content = section ? section.querySelector(".sidebar-section-content") : null;
            if (content && !content.classList.contains("collapsed")) {
                toggle.classList.add("expanded");
            }

            toggle.addEventListener("click", (e) => {
                e.preventDefault();
                const section = toggle.closest(".sidebar-section");
                const content = section.querySelector(".sidebar-section-content");

                if (content.classList.contains("collapsed")) {
                    content.classList.remove("collapsed");
                    toggle.classList.add("expanded");
                } else {
                    content.classList.add("collapsed");
                    toggle.classList.remove("expanded");
                }
            });
        });
    }

    updateActiveSidebarItem() {
        const hash = window.location.hash || "#/";

        // Remove active classes from all sidebar items (desktop + mobile)
        document.querySelectorAll(".sidebar-nav-item, .sidebar-tool-link").forEach((el) => {
            el.classList.remove("sidebar-nav-item-active", "sidebar-tool-link-active");
        });

        if (hash === "#/" || hash === "") {
            const dashboardLinks = document.querySelectorAll("[data-section='dashboard']");
            dashboardLinks.forEach((el) => el.classList.add("sidebar-nav-item-active"));
        } else if (hash.startsWith("#/tool/")) {
            const toolName = hash.split("/")[2];
            const toolLinks = document.querySelectorAll(`[data-tool="${toolName}"]`);
            toolLinks.forEach((el) => el.classList.add("sidebar-tool-link-active"));

             // Expand the section containing this tool
            toolLinks.forEach((link) => {
                const section = link.closest(".sidebar-section");
                if (section) {
                    const content = section.querySelector(".sidebar-section-content");
                    const toggle = section.querySelector(".sidebar-section-toggle");
                    if (content && toggle) {
                        content.classList.remove("collapsed");
                        toggle.classList.add("expanded");
                    }
                }
            });
        }
    }

    /* ─── Feature Guide ────────────────────────────────────────────────────── */

    renderFeatureGuide() {
        const grid = document.getElementById("feature-guide-grid");
        if (!grid) return;

        grid.innerHTML = "";

        TOOLS.forEach((tool) => {
            const colors = COLOR_CLASSES[tool.color];
            const card = document.createElement("div");
            card.className = "feature-card";
            card.dataset.category = tool.category;

            card.innerHTML = `
                <div class="feature-card-header">
                    <div class="feature-card-icon ${colors.bg}">
                        <i class="fas fa-${tool.icon} text-white text-xl"></i>
                    </div>
                    <h3 class="feature-card-title">${tool.label}</h3>
                </div>
                <p class="feature-card-description">${tool.detailedDescription || tool.description}</p>
                <div class="feature-card-best-for">
                    <div class="feature-card-best-for-label">Best for</div>
                    <div class="feature-card-best-for-text">${tool.bestFor}</div>
                </div>
                <div class="feature-card-output">
                    <span class="text-gray-500">Output:</span>
                    <span class="feature-card-output-format">${tool.outputFormat}</span>
                </div>
            `;

            grid.appendChild(card);
        });
    }

    setupCategoryFilters() {
        const filterContainer = document.getElementById("feature-guide-section");
        if (!filterContainer) return;

        filterContainer.addEventListener("click", (e) => {
            if (e.target.classList.contains("category-filter-btn")) {
                const btn = e.target;
                const category = btn.dataset.category;

                // Update active button
                const allBtns = filterContainer.querySelectorAll(".category-filter-btn");
                allBtns.forEach((b) => b.classList.remove("active"));
                btn.classList.add("active");

                // Filter features
                const featureCards = document.querySelectorAll("#feature-guide-grid .feature-card");
                featureCards.forEach((card) => {
                    if (category === "all" || card.dataset.category === category) {
                        card.style.display = "";
                    } else {
                        card.style.display = "none";
                    }
                });
            }
        });
    }

    /* ─── Tool Search ──────────────────────────────────────────────────────── */

    setupToolSearch() {
        const searchInput = document.getElementById("tool-search");
        const clearBtn = document.getElementById("clear-search");
        const noResults = document.getElementById("no-results");
        const toolGrid = document.getElementById("tool-grid");

        if (!searchInput) return;

        searchInput.addEventListener("input", (e) => {
            const query = e.target.value.toLowerCase().trim();
            const toolCards = toolGrid.querySelectorAll(".tool-card");

            let visibleCount = 0;
            toolCards.forEach((card) => {
                const title = card.querySelector(".tool-card-title").textContent.toLowerCase();
                const description = card.querySelector(".tool-card-description").textContent.toLowerCase();
                const when = card.querySelector(".tool-card-when").textContent.toLowerCase();

                if (title.includes(query) || description.includes(query) || when.includes(query)) {
                    card.style.display = "";
                    visibleCount++;
                } else {
                    card.style.display = "none";
                }
            });

            // Show/hide no results message
            if (query && visibleCount === 0) {
                noResults.classList.remove("hidden");
                toolGrid.classList.add("hidden");
            } else {
                noResults.classList.add("hidden");
                toolGrid.classList.remove("hidden");
            }

            // Show/hide clear button
            if (query) {
                clearBtn.classList.remove("hidden");
            } else {
                clearBtn.classList.add("hidden");
            }
        });

        if (clearBtn) {
            clearBtn.addEventListener("click", () => {
                searchInput.value = "";
                searchInput.dispatchEvent(new Event("input"));
                searchInput.focus();
            });
        }
    }

    /* ─── Recently Used Tools ──────────────────────────────────────────────── */

    trackToolUsage(tool) {
        try {
            const recent = JSON.parse(localStorage.getItem(RECENT_TOOLS_KEY) || "[]");
            // Remove if already exists
            const filtered = recent.filter((t) => t.name !== tool.name);
            // Add to front
            filtered.unshift({ name: tool.name, label: tool.label, timestamp: Date.now() });
            // Keep only last N
            const limited = filtered.slice(0, MAX_RECENT_TOOLS);
            localStorage.setItem(RECENT_TOOLS_KEY, JSON.stringify(limited));
        } catch (e) {
            // localStorage might not be available
        }
    }

    renderRecentTools() {
        const container = document.getElementById("recent-tools-section");
        const grid = document.getElementById("recent-tools-grid");
        if (!container || !grid) return;

        try {
            const recent = JSON.parse(localStorage.getItem(RECENT_TOOLS_KEY) || "[]");

            if (recent.length === 0) {
                container.classList.add("hidden");
                return;
            }

            container.classList.remove("hidden");
            grid.innerHTML = "";

            recent.forEach((recentTool) => {
                const tool = TOOLS.find((t) => t.name === recentTool.name);
                if (!tool) return;

                const colors = COLOR_CLASSES[tool.color];
                const categoryLabel = CATEGORY_LABELS[tool.category] || tool.category;
                const card = document.createElement("div");
                card.className = `tool-card ${tool.color} bg-white rounded-xl shadow-md p-6 cursor-pointer transition-all duration-200 hover:shadow-xl hover:-translate-y-1`;
                card.innerHTML = `
                    <span class="category-badge ${tool.category}">${categoryLabel}</span>
                    <div class="flex items-center gap-4 mb-3">
                        <div class="tool-card-icon ${colors.bg}">
                            <i class="fas fa-${tool.icon} text-white text-xl"></i>
                        </div>
                        <h3 class="tool-card-title">${tool.label}</h3>
                    </div>
                    <p class="tool-card-description">${tool.description}</p>
                    <button class="launch-btn mt-4 w-full flex items-center justify-center gap-2" data-tool="${tool.name}">
                        <i class="fas fa-rocket"></i>
                        Launch
                    </button>
                `;
                card.addEventListener("click", () => {
                    window.location.hash = `#/tool/${tool.name}`;
                });
                const launchBtn = card.querySelector(".launch-btn");
                launchBtn.addEventListener("click", (e) => {
                    e.stopPropagation();
                    window.location.hash = `#/tool/${tool.name}`;
                });
                grid.appendChild(card);
            });
        } catch (e) {
            container.classList.add("hidden");
        }
    }

    /* ─── Hero CTA ──────────────────────────────────────────────────────────── */

    setupHeroCta() {
        const ctaBtn = document.getElementById("hero-cta-btn");
        const toolGrid = document.getElementById("tool-grid");

        if (!ctaBtn || !toolGrid) return;

        ctaBtn.addEventListener("click", () => {
            toolGrid.scrollIntoView({ behavior: "smooth", block: "start" });
        });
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
        this.updateActiveSidebarItem();
    }

    showHome() {
        document.getElementById("home-view").classList.remove("hidden");
        document.getElementById("tool-view").classList.add("hidden");
        this.clearSearch();
        this.renderToolGrid();
        this.renderFeatureGuide();
        this.renderRecentTools();
        this.updateActiveSidebarItem();
        if (this.pollInterval) {
            clearInterval(this.pollInterval);
            this.pollInterval = null;
        }
    }

    clearSearch() {
        const searchInput = document.getElementById("tool-search");
        const clearBtn = document.getElementById("clear-search");
        const noResults = document.getElementById("no-results");
        const toolGrid = document.getElementById("tool-grid");

        if (searchInput) searchInput.value = "";
        if (clearBtn) clearBtn.classList.add("hidden");
        if (noResults) noResults.classList.add("hidden");
        if (toolGrid) toolGrid.classList.remove("hidden");
    }

    /* ─── Tool Grid ────────────────────────────────────────────────────────── */

    renderToolGrid() {
        const grid = document.getElementById("tool-grid");
        grid.innerHTML = "";
        TOOLS.forEach((tool) => {
            const colors = COLOR_CLASSES[tool.color];
            const categoryLabel = CATEGORY_LABELS[tool.category] || tool.category;
            const card = document.createElement("div");
            card.className = `tool-card ${tool.color} bg-white rounded-xl shadow-md p-6 cursor-pointer transition-all duration-200 hover:shadow-xl hover:-translate-y-1`;
            card.innerHTML = `
                <span class="category-badge ${tool.category}">${categoryLabel}</span>
                <div class="flex items-center gap-4 mb-3">
                    <div class="tool-card-icon ${colors.bg}">
                        <i class="fas fa-${tool.icon} text-white text-xl"></i>
                    </div>
                    <h3 class="tool-card-title">${tool.label}</h3>
                </div>
                <p class="tool-card-description">${tool.description}</p>
                <p class="tool-card-when">${tool.whenToUse || ""}</p>
                <button class="launch-btn mt-4 w-full flex items-center justify-center gap-2" data-tool="${tool.name}">
                    <i class="fas fa-rocket"></i>
                    Launch
                </button>
            `;
            card.addEventListener("click", () => {
                window.location.hash = `#/tool/${tool.name}`;
            });
            const launchBtn = card.querySelector(".launch-btn");
            launchBtn.addEventListener("click", (e) => {
                e.stopPropagation();
                window.location.hash = `#/tool/${tool.name}`;
            });
            grid.appendChild(card);
        });
    }

    /* ─── Tool View ────────────────────────────────────────────────────────── */

    showTool(tool) {
        document.getElementById("home-view").classList.add("hidden");
        document.getElementById("tool-view").classList.remove("hidden");

        this.currentTool = tool;
        this.files = [];
        this.taskId = null;

        // Track usage for recently used tools
        this.trackToolUsage(tool);

        // Update active tool header
        document.getElementById("tool-title").textContent = tool.label;
        document.getElementById("tool-description").textContent = tool.description;
        document.getElementById("drop-hint").textContent =
            `Supported: ${tool.accepts.replace(/\./g, "").toUpperCase().replace(/,/g, ", ")}`;
        document.getElementById("file-input").accept = tool.accepts;
        document.getElementById("file-input").multiple = tool.multiple;

        // Set header icon
        const headerIcon = document.getElementById("tool-header-icon");
        const colors = COLOR_CLASSES[tool.color];
        headerIcon.className = `w-10 h-10 rounded-lg flex items-center justify-center text-white text-xl ${colors.bg}`;
        headerIcon.innerHTML = `<i class="fas fa-${tool.icon}"></i>`;

        this.resetState();
        this.renderOptions(tool);
        this.setupDropZone(tool);
        this.updateStepIndicators(1);
        this.updateActiveSidebarItem();
        this.clearSearch();
    }

    resetState() {
        document.getElementById("file-list-container").classList.add("hidden");
        document.getElementById("progress-section").classList.add("hidden");
        document.getElementById("results-section").classList.add("hidden");
        document.getElementById("error-message").classList.add("hidden");
        document.getElementById("compression-stats").classList.add("hidden");
        document.getElementById("result-file-info").classList.add("hidden");
        document.getElementById("file-rejection-msg").classList.add("hidden");
        document.getElementById("process-btn").disabled = true;
        document.getElementById("process-btn-text").textContent = "Process";
        document.getElementById("process-spinner").classList.add("hidden");
        document.getElementById("download-btn").classList.add("hidden");
        document.getElementById("download-btn").href = "#";
        document.getElementById("progress-task-id").classList.add("hidden");
    }

    updateStepIndicators(step) {
        const steps = [
            { el: document.getElementById("step-1"), circle: document.querySelector("#step-1 .step-circle"), label: document.querySelector("#step-1 .step-label") },
            { el: document.getElementById("step-2"), circle: document.querySelector("#step-2 .step-circle"), label: document.querySelector("#step-2 .step-label") },
            { el: document.getElementById("step-3"), circle: document.querySelector("#step-3 .step-circle"), label: document.querySelector("#step-3 .step-label") },
        ];

        steps.forEach((s, i) => {
            s.circle.classList.remove("active", "complete");
            s.label.classList.remove("active", "complete");

            if (i + 1 < step) {
                s.circle.classList.add("complete");
                s.label.classList.add("complete");
            } else if (i + 1 === step) {
                s.circle.classList.add("active");
                s.label.classList.add("active");
            }
        });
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
                input.className = "w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm";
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
                input.className = "w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm";
                input.name = opt.name;
                input.placeholder = opt.placeholder || "";
            } else if (opt.type === "number") {
                input = document.createElement("input");
                input.type = "number";
                input.className = "w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm";
                input.name = opt.name;
                input.placeholder = opt.placeholder || "";
                input.min = "0";
                input.step = "1";
            } else if (opt.type === "password") {
                input = document.createElement("input");
                input.type = "password";
                input.className = "w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm";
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
        let dropZone = document.getElementById("drop-zone");
        let fileInput = document.getElementById("file-input");

        // Remove existing listeners to avoid duplicates
        dropZone.replaceWith(dropZone.cloneNode(true));
        fileInput.replaceWith(fileInput.cloneNode(true));

        dropZone = document.getElementById("drop-zone");
        fileInput = document.getElementById("file-input");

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

        const filtered = [];
        const rejected = [];

        newFiles.forEach((file) => {
            const ext = "." + file.name.split(".").pop().toLowerCase();
            if (acceptedTypes.some((t) => t === ext || t === "." + ext.replace(".", ""))) {
                filtered.push(file);
            } else {
                rejected.push(file.name);
            }
        });

        // Show rejection message if some files were filtered out
        const rejectionMsg = document.getElementById("file-rejection-msg");
        const rejectionText = document.getElementById("rejection-text");
        if (rejected.length > 0 && filtered.length === 0) {
            const acceptedStr = tool.accepts.replace(/\./g, "").toUpperCase().replace(/,/g, ", ");
            rejectionText.textContent = `No valid files selected. Supported formats: ${acceptedStr}. Rejected: ${rejected.join(", ")}`;
            rejectionMsg.classList.remove("hidden");
        } else if (rejected.length > 0) {
            const acceptedStr = tool.accepts.replace(/\./g, "").toUpperCase().replace(/,/g, ", ");
            rejectionText.textContent = `Some files were not accepted (supported: ${acceptedStr}). Rejected: ${rejected.join(", ")}`;
            rejectionMsg.classList.remove("hidden");
        } else {
            rejectionMsg.classList.add("hidden");
        }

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
            this.updateStepIndicators(1);
            return;
        }

        container.classList.remove("hidden");
        processBtn.disabled = false;
        this.updateStepIndicators(2);

        list.innerHTML = "";
        this.files.forEach((file, index) => {
            const li = document.createElement("li");
            li.className = "flex items-center gap-3 p-3 bg-gray-50 rounded-lg border border-gray-200";
            li.draggable = true;
            li.dataset.index = index;

            const ext = file.name.split(".").pop().toLowerCase();
            const iconMap = {
                pdf: "fa-file-pdf text-red-500",
                jpg: "fa-file-image text-blue-500",
                jpeg: "fa-file-image text-blue-500",
                png: "fa-file-image text-blue-500",
                doc: "fa-file-word text-blue-600",
                docx: "fa-file-word text-blue-600",
                xls: "fa-file-excel text-green-600",
                xlsx: "fa-file-excel text-green-600",
                ppt: "fa-file-powerpoint text-orange-600",
                pptx: "fa-file-powerpoint text-orange-600",
            };
            const iconClass = iconMap[ext] || "fa-file text-gray-500";

            li.innerHTML = `
                <div class="drag-handle cursor-move text-gray-400 hover:text-gray-600">
                    <i class="fas fa-grip-lines"></i>
                </div>
                <div class="flex-shrink-0 w-10 h-10 bg-gray-200 rounded-lg flex items-center justify-center overflow-hidden">
                    <i class="fas ${iconClass} text-xl"></i>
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

        let options = this.getOptions();

        // Tool-specific option validation
        if (this.currentTool.name === "protect") {
            if (!options.password) {
                this.showError("Please enter a password");
                return;
            }
        }
        if (this.currentTool.name === "split" && options.mode === "ranges" && !options.ranges) {
            this.showError("Please enter page ranges");
            return;
        }

        // Map OCR mode to skip_text / force_ocr
        if (this.currentTool.name === "ocr") {
            if (options.ocr_mode === "force") {
                options.force_ocr = true;
                options.skip_text = false;
            } else {
                options.force_ocr = false;
                options.skip_text = true;
            }
            delete options.ocr_mode;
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
                let errorDetail = "Upload failed";
                try {
                    const error = await response.json();
                    errorDetail = error.detail || `HTTP ${response.status}`;
                } catch (e) {
                    errorDetail = `HTTP ${response.status} ${response.statusText || ""}`;
                }

                // Provide user-friendly messages for common errors
                if (response.status === 0) {
                    errorDetail = "Network error: Unable to reach the server. Please ensure the application is running.";
                } else if (response.status === 413) {
                    errorDetail = "File too large. Maximum file size is 50 MB.";
                } else if (response.status === 415) {
                    errorDetail = "Invalid file format. The file content does not match its extension.";
                } else if (response.status === 503) {
                    errorDetail = "Service unavailable. Redis may not be running. Please check your Docker setup.";
                }

                throw new Error(errorDetail);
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
        document.getElementById("progress-task-id").classList.remove("hidden");
        document.getElementById("progress-task-id").querySelector(".font-mono").textContent = this.taskId;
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
                    this.updateStepIndicators(3);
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
        }, 500);
    }

    showResults(task) {
        document.getElementById("progress-section").classList.add("hidden");
        document.getElementById("results-section").classList.remove("hidden");

        const downloadBtn = document.getElementById("download-btn");
        downloadBtn.href = `/api/tasks/${this.taskId}/download`;
        downloadBtn.classList.remove("hidden");

        // Show file info
        const fileInfo = document.getElementById("result-file-info");
        if (task.output_filename) {
            fileInfo.classList.remove("hidden");
            document.getElementById("result-filename").textContent = task.output_filename;
            document.getElementById("result-original-size").textContent =
                task.original_size ? this.formatFileSize(task.original_size) : "—";
            document.getElementById("result-output-size").textContent =
                task.output_size ? this.formatFileSize(task.output_size) : "—";
        } else {
            fileInfo.classList.add("hidden");
        }

        // Show compression stats for compress tool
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
        document.getElementById("result-file-info").classList.add("hidden");
    }

    /* ─── Modal ────────────────────────────────────────────────────────────── */

    setupModal() {
        const links = document.querySelectorAll(".how-it-works-trigger");
        const modal = document.getElementById("how-it-works-modal");
        const closeBtn = document.getElementById("close-modal");

        links.forEach((link) => {
            if (link) {
                link.addEventListener("click", (e) => {
                    e.preventDefault();
                    modal.classList.remove("hidden");
                });
            }
        });

        closeBtn.addEventListener("click", () => {
            modal.classList.add("hidden");
        });

        modal.addEventListener("click", (e) => {
            if (e.target === modal) {
                modal.classList.add("hidden");
            }
        });

        // Close with Escape key
        document.addEventListener("keydown", (e) => {
            if (e.key === "Escape" && !modal.classList.contains("hidden")) {
                modal.classList.add("hidden");
            }
        });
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
        app.updateStepIndicators(1);
    });
});
