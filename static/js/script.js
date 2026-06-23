// ============================================================
//  script.js — Client-side interactivity
//
//  JavaScript runs in the BROWSER, not on the server.
//  It makes the page feel alive: animations, interactions, etc.
//  Flask/Python has already rendered the HTML before this runs.
// ============================================================


// ── Fade-in animation for sticker cards ─────────────────────
// When the page loads, animate each sticker card into view,
// staggered so they appear one after another.
document.addEventListener('DOMContentLoaded', () => {

    // Select all sticker cards on the page
    const cards = document.querySelectorAll('.sticker-card');

    // IntersectionObserver watches when an element enters the viewport
    // This is more performant than a scroll event listener
    const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry, i) => {
            if (entry.isIntersecting) {
                // Delay each card slightly more than the previous one
                // so they stagger in sequence (0ms, 60ms, 120ms, ...)
                setTimeout(() => {
                    entry.target.classList.add('fade-up');
                }, i * 60);

                // Stop watching this card once it's animated in
                observer.unobserve(entry.target);
            }
        });
    }, {
        threshold: 0.1  // trigger when 10% of the card is visible
    });

    // Start observing each card
    cards.forEach(card => observer.observe(card));

});


// ── Active nav link highlight ────────────────────────────────
// Adds an 'active' class to the nav link that matches the current URL.
// This lets CSS highlight the current page in the navbar.
(function highlightActiveNav() {
    const links = document.querySelectorAll('.nav-link');
    const currentPath = window.location.pathname;

    links.forEach(link => {
        // link.getAttribute('href') gives the URL string like '/stickers'
        if (link.getAttribute('href') === currentPath) {
            link.style.color = 'var(--text)';
            link.style.background = 'var(--bg-card)';
        }
    });
})();
