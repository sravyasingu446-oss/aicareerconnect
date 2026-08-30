/**
 * app.js — Shared client-side utilities
 *
 * Minimal global JS. Page-specific logic lives in inline <script> blocks
 * inside each template (keeps JS co-located with the HTML it controls).
 */

// Auto-dismiss flash alerts after 5 seconds
document.querySelectorAll('.alert').forEach((el) => {
    setTimeout(() => {
        el.style.transition = 'opacity .4s ease';
        el.style.opacity = '0';
        setTimeout(() => el.remove(), 400);
    }, 5000);
});
