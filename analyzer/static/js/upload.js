/* ==========================================================================
   AI Resume Analyzer - File Upload & Drag-and-Drop Handler
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('resume_file_input');
    const fileNameDisplay = document.getElementById('file_name_display');
    const selectedFileText = document.getElementById('selected_file_text');
    const uploadForm = document.getElementById('resume_upload_form');
    const scanProgressModal = document.getElementById('scan_progress_modal');

    if (!dropzone || !fileInput) return;

    // Trigger File Input Click
    dropzone.addEventListener('click', (e) => {
        if (e.target.tagName !== 'INPUT') {
            fileInput.click();
        }
    });

    // Drag & Drop Events
    ['dragenter', 'dragover'].forEach(eventName => {
        dropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropzone.classList.add('dragover');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
            dropzone.classList.remove('dragover');
        }, false);
    });

    // Handle File Drop
    dropzone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;

        if (files.length > 0) {
            fileInput.files = files;
            updateFileName(files[0].name);
        }
    });

    // Handle File Selection via Input
    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) {
            updateFileName(fileInput.files[0].name);
        }
    });

    function updateFileName(name) {
        if (selectedFileText && fileNameDisplay) {
            selectedFileText.textContent = name;
            fileNameDisplay.style.display = 'inline-flex';
        }
    }

    // Form Submit Loader Animation
    if (uploadForm) {
        uploadForm.addEventListener('submit', () => {
            if (scanProgressModal) {
                scanProgressModal.style.display = 'flex';
            }
        });
    }
});
