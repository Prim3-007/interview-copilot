/**
 * Interview Copilot — Frontend Logic
 * Handles file upload, analysis request, progress animation, and Markdown rendering.
 */

// ═══════════════════════════════════════════════════════════════════
//  STATE
// ═══════════════════════════════════════════════════════════════════

const state = {
    jdFile: null,
    resumeFile: null,
    jdText: '',
    resumeText: '',
    prepPackage: '',
    filename: '',
    isAnalyzing: false,
};

// ═══════════════════════════════════════════════════════════════════
//  DOM ELEMENTS
// ═══════════════════════════════════════════════════════════════════

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

const els = {
    // Inputs
    company: $('#company'),
    role: $('#role'),
    jdText: $('#jdText'),
    resumeText: $('#resumeText'),
    jdFile: $('#jdFile'),
    resumeFile: $('#resumeFile'),
    jdZone: $('#jdZone'),
    resumeZone: $('#resumeZone'),
    jdPlaceholder: $('#jdPlaceholder'),
    resumePlaceholder: $('#resumePlaceholder'),
    jdFileInfo: $('#jdFileInfo'),
    resumeFileInfo: $('#resumeFileInfo'),
    jdFileName: $('#jdFileName'),
    resumeFileName: $('#resumeFileName'),
    jdRemoveFile: $('#jdRemoveFile'),
    resumeRemoveFile: $('#resumeRemoveFile'),

    // Sections
    inputSection: $('#inputSection'),
    progressSection: $('#progressSection'),
    resultsSection: $('#resultsSection'),
    errorSection: $('#errorSection'),

    // Actions
    analyzeBtn: $('#analyzeBtn'),
    downloadBtn: $('#downloadBtn'),
    newAnalysisBtn: $('#newAnalysisBtn'),
    retryBtn: $('#retryBtn'),

    // Progress
    progressSteps: $('#progressSteps'),

    // Results
    scoreValue: $('#scoreValue'),
    scoreFill: $('#scoreFill'),
    greenCount: $('#greenCount'),
    yellowCount: $('#yellowCount'),
    redCount: $('#redCount'),
    resultContent: $('#resultContent'),
    errorMessage: $('#errorMessage'),
};

// ═══════════════════════════════════════════════════════════════════
//  FILE UPLOAD HANDLING
// ═══════════════════════════════════════════════════════════════════

function setupFileUpload(zone, fileInput, placeholder, fileInfo, fileName, removeBtn, type) {
    // Prevent clicks on the file input from bubbling up to the zone
    fileInput.addEventListener('click', (e) => {
        e.stopPropagation();
    });

    // Click on zone triggers file input programmatically
    zone.addEventListener('click', (e) => {
        if (e.target === removeBtn || removeBtn.contains(e.target)) return;
        if (e.target === fileInput) return;
        fileInput.click();
    });

    // File selected via file dialog
    fileInput.addEventListener('change', (e) => {
        if (e.target.files && e.target.files.length > 0) {
            handleFile(e.target.files[0], type, placeholder, fileInfo, fileName, zone);
        }
    });

    // Drag & drop
    zone.addEventListener('dragover', (e) => {
        e.preventDefault();
        e.stopPropagation();
        zone.classList.add('drag-over');
    });

    zone.addEventListener('dragleave', (e) => {
        e.preventDefault();
        e.stopPropagation();
        zone.classList.remove('drag-over');
    });

    zone.addEventListener('drop', (e) => {
        e.preventDefault();
        e.stopPropagation();
        zone.classList.remove('drag-over');
        if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
            handleFile(e.dataTransfer.files[0], type, placeholder, fileInfo, fileName, zone);
        }
    });

    // Remove file
    removeBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        e.preventDefault();
        state[`${type}File`] = null;
        fileInput.value = '';
        placeholder.style.display = 'flex';
        fileInfo.style.display = 'none';
        zone.classList.remove('has-file');
    });
}

function handleFile(file, type, placeholder, fileInfo, fileName, zone) {
    state[`${type}File`] = file;
    fileName.textContent = `${file.name} (${formatFileSize(file.size)})`;
    placeholder.style.display = 'none';
    fileInfo.style.display = 'flex';
    zone.classList.add('has-file');
}

function formatFileSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

// ═══════════════════════════════════════════════════════════════════
//  PROGRESS ANIMATION (timer-based, no server polling)
// ═══════════════════════════════════════════════════════════════════

let progressTimer = null;

function startProgressAnimation() {
    // Animate through steps on a timer while the server processes
    // Step timing: 0s=step1, 3s=step2, 7s=step3, 11s=step4
    const schedule = [
        { step: 1, delay: 0 },
        { step: 2, delay: 3000 },
        { step: 3, delay: 7000 },
        { step: 4, delay: 11000 },
    ];

    schedule.forEach(({ step, delay }) => {
        const timer = setTimeout(() => {
            if (state.isAnalyzing) {
                updateProgress(step);
            }
        }, delay);
        if (!progressTimer) progressTimer = [];
        progressTimer.push(timer);
    });
}

function stopProgressAnimation() {
    if (progressTimer && Array.isArray(progressTimer)) {
        progressTimer.forEach(t => clearTimeout(t));
    }
    progressTimer = null;
}

// ═══════════════════════════════════════════════════════════════════
//  ANALYSIS
// ═══════════════════════════════════════════════════════════════════

async function startAnalysis() {
    const company = els.company.value.trim();
    const role = els.role.value.trim();
    const jdText = els.jdText.value.trim();
    const resumeText = els.resumeText.value.trim();

    // Validate: need either text or file for both JD and Resume
    const hasJd = jdText || state.jdFile;
    const hasResume = resumeText || state.resumeFile;

    if (!hasJd || !hasResume) {
        shakeButton();
        alert('Please provide both a Job Description and a Resume (either paste text or upload a file).');
        return;
    }

    state.isAnalyzing = true;
    els.analyzeBtn.disabled = true;
    showSection('progress');
    resetProgress();
    startProgressAnimation();

    try {
        // Build form data
        const formData = new FormData();
        formData.append('company', company);
        formData.append('role', role);

        if (state.jdFile) {
            formData.append('jd_file', state.jdFile);
        } else {
            formData.append('jd_text', jdText);
        }

        if (state.resumeFile) {
            formData.append('resume_file', state.resumeFile);
        } else {
            formData.append('resume_text', resumeText);
        }

        // Single synchronous request — server does all the work
        const response = await fetch('/api/analyze', {
            method: 'POST',
            body: formData,
        });

        const data = await response.json();

        stopProgressAnimation();

        if (!response.ok || !data.success) {
            throw new Error(data.error || `Server error: ${response.status}`);
        }

        // Mark all progress steps complete
        updateProgress(5);

        state.prepPackage = data.prep_package;
        state.filename = data.filename;
        showResults(data);

    } catch (err) {
        stopProgressAnimation();
        showError(err.message);
    } finally {
        state.isAnalyzing = false;
        els.analyzeBtn.disabled = false;
    }
}

// ═══════════════════════════════════════════════════════════════════
//  PROGRESS UI
// ═══════════════════════════════════════════════════════════════════

function resetProgress() {
    $$('.progress-step').forEach(step => {
        step.classList.remove('active', 'completed');
    });
}

function updateProgress(step) {
    $$('.progress-step').forEach(el => {
        const s = parseInt(el.dataset.step);
        if (s < step) {
            el.classList.remove('active');
            el.classList.add('completed');
        } else if (s === step) {
            el.classList.add('active');
            el.classList.remove('completed');
        } else {
            el.classList.remove('active', 'completed');
        }
    });
}

// ═══════════════════════════════════════════════════════════════════
//  RESULTS UI
// ═══════════════════════════════════════════════════════════════════

function showResults(data) {
    // Animate score ring
    const score = data.match_score || 0;
    const circumference = 2 * Math.PI * 52; // r=52 in SVG
    const offset = circumference - (score / 100) * circumference;

    // Set score color based on value
    let scoreColor;
    if (score >= 70) scoreColor = 'var(--green)';
    else if (score >= 45) scoreColor = 'var(--yellow)';
    else scoreColor = 'var(--red)';

    els.scoreFill.style.stroke = scoreColor;

    setTimeout(() => {
        els.scoreFill.style.strokeDashoffset = offset;
        animateCount(els.scoreValue, score, '%');
    }, 100);

    // Animate flag counts
    animateCount(els.greenCount, data.green_flags || 0);
    animateCount(els.yellowCount, data.yellow_flags || 0);
    animateCount(els.redCount, data.red_flags || 0);

    // Render Markdown
    if (typeof marked !== 'undefined') {
        marked.setOptions({
            breaks: true,
            gfm: true,
        });
        els.resultContent.innerHTML = marked.parse(data.prep_package || '');
    } else {
        els.resultContent.innerText = data.prep_package || 'No content generated.';
    }

    showSection('results');
}

function animateCount(el, target, suffix = '') {
    let current = 0;
    const duration = 1000;
    const start = performance.now();

    function tick(now) {
        const elapsed = now - start;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);    // ease-out cubic
        current = Math.round(eased * target);
        el.textContent = current + suffix;

        if (progress < 1) {
            requestAnimationFrame(tick);
        }
    }

    requestAnimationFrame(tick);
}

// ═══════════════════════════════════════════════════════════════════
//  DOWNLOAD
// ═══════════════════════════════════════════════════════════════════

function downloadPrepPackage() {
    console.log("Download requested.");
    if (!state.prepPackage) {
        console.warn("No prep package found in state.");
        return;
    }

    try {
        const text = state.prepPackage;
        const filename = state.filename || 'Prep_Package.md';
        const blob = new Blob([text], { type: 'text/markdown;charset=utf-8' });

        // Use modern approach
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.download = filename;

        document.body.appendChild(a);
        a.click();

        // Clean up
        setTimeout(() => {
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);
        }, 100);
        console.log("Download triggered for", filename);
    } catch (err) {
        console.error("Download failed:", err);
        alert("Failed to download file. Please copy the text manually.");
    }
}

// ═══════════════════════════════════════════════════════════════════
//  SECTION MANAGEMENT
// ═══════════════════════════════════════════════════════════════════

function showSection(section) {
    els.inputSection.style.display = section === 'input' ? 'block' : 'none';
    els.progressSection.style.display = section === 'progress' ? 'block' : 'none';
    els.resultsSection.style.display = section === 'results' ? 'block' : 'none';
    els.errorSection.style.display = section === 'error' ? 'block' : 'none';

    if (section === 'results' || section === 'error') {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
}

function showError(message) {
    els.errorMessage.textContent = message;
    showSection('error');
}

function resetToInput() {
    state.prepPackage = '';
    state.filename = '';
    els.scoreFill.style.strokeDashoffset = 327;
    showSection('input');
}

function shakeButton() {
    els.analyzeBtn.style.animation = 'shake 0.5s ease';
    setTimeout(() => { els.analyzeBtn.style.animation = ''; }, 500);
}

// ═══════════════════════════════════════════════════════════════════
//  INITIALIZATION
// ═══════════════════════════════════════════════════════════════════

document.addEventListener('DOMContentLoaded', () => {
    // Setup file uploads
    setupFileUpload(
        els.jdZone, els.jdFile, els.jdPlaceholder,
        els.jdFileInfo, els.jdFileName, els.jdRemoveFile, 'jd'
    );
    setupFileUpload(
        els.resumeZone, els.resumeFile, els.resumePlaceholder,
        els.resumeFileInfo, els.resumeFileName, els.resumeRemoveFile, 'resume'
    );

    // CTA button
    els.analyzeBtn.addEventListener('click', startAnalysis);

    // Download button
    els.downloadBtn.addEventListener('click', downloadPrepPackage);

    // New analysis button
    els.newAnalysisBtn.addEventListener('click', resetToInput);

    // Retry button
    els.retryBtn.addEventListener('click', resetToInput);

    // Keyboard shortcut: Ctrl/Cmd + Enter to submit
    document.addEventListener('keydown', (e) => {
        if ((e.metaKey || e.ctrlKey) && e.key === 'Enter' && !state.isAnalyzing) {
            startAnalysis();
        }
    });
});

// Add shake animation dynamically
const style = document.createElement('style');
style.textContent = `
    @keyframes shake {
        0%, 100% { transform: translateX(0); }
        20% { transform: translateX(-8px); }
        40% { transform: translateX(8px); }
        60% { transform: translateX(-4px); }
        80% { transform: translateX(4px); }
    }
`;
document.head.appendChild(style);
