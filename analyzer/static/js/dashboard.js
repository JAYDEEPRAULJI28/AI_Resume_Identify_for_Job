/* ==========================================================================
   AI Resume Analyzer - Dashboard & Gauge Animation Handler
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Animate Circular ATS Score Gauge
    const gaugeFill = document.getElementById('gauge_fill');
    const gaugeScoreText = document.getElementById('gauge_score_val');

    if (gaugeFill && gaugeScoreText) {
        const targetScore = parseInt(gaugeScoreText.getAttribute('data-score') || '0');
        
        // Calculate stroke-dashoffset (Circle circumference ~ 440)
        const circumference = 440;
        const offset = circumference - (targetScore / 100) * circumference;

        setTimeout(() => {
            gaugeFill.style.strokeDashoffset = offset;
        }, 200);

        // Color threshold
        if (targetScore >= 80) {
            gaugeFill.style.stroke = '#10b981'; // Emerald Green
        } else if (targetScore >= 60) {
            gaugeFill.style.stroke = '#f59e0b'; // Amber Warning
        } else {
            gaugeFill.style.stroke = '#ef4444'; // Red
        }
    }

    // 2. Animate Sub-score Progress Bars
    const progressBars = document.querySelectorAll('.progress-bar-fill');
    progressBars.forEach(bar => {
        const targetWidth = bar.getAttribute('data-width') || '0%';
        setTimeout(() => {
            bar.style.width = targetWidth;
        }, 300);
    });

    // 3. Tab Switching on Analysis Detail
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabPanes = document.querySelectorAll('.tab-pane');

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => b.classList.remove('active'));
            tabPanes.forEach(p => p.style.display = 'none');

            btn.classList.add('active');
            const targetPane = document.getElementById(btn.getAttribute('data-tab'));
            if (targetPane) targetPane.style.display = 'block';
        });
    });
});
