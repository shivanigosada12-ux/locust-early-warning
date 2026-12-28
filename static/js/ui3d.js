/* ============================================================
   LOCUSTGUARD — 3D TILT & AMBIENT PARTICLE ENGINE
   ============================================================ */

(function () {
    const prefersReduced =
        window.matchMedia &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    // 1. Subtle 3D perspective mouse-tilt on cards
    if (!prefersReduced) {
        document.querySelectorAll(".tilt-card").forEach((card) => {
            const maxTilt = 5.5;
            card.addEventListener("mousemove", (e) => {
                const rect = card.getBoundingClientRect();
                const x = (e.clientX - rect.left) / rect.width;
                const y = (e.clientY - rect.top) / rect.height;
                const rotY = (x - 0.5) * maxTilt * 2;
                const rotX = (0.5 - y) * maxTilt * 2;
                card.style.transform = `perspective(1000px) rotateX(${rotX.toFixed(2)}deg) rotateY(${rotY.toFixed(2)}deg) translateZ(6px)`;
            });
            card.addEventListener("mouseleave", () => {
                card.style.transform = "";
            });
        });
    }

    // 2. Subtle floating emerald dust particles on background canvas
    const canvas = document.getElementById("bgCanvas");
    if (!canvas || prefersReduced) return;

    const ctx = canvas.getContext("2d");
    let width = 0;
    let height = 0;
    const particles = [];
    const COUNT = 42;

    function resize() {
        width = canvas.width = window.innerWidth;
        height = canvas.height = window.innerHeight;
    }

    function init() {
        resize();
        particles.length = 0;
        for (let i = 0; i < COUNT; i++) {
            particles.push({
                x: Math.random() * width,
                y: Math.random() * height,
                r: Math.random() * 2 + 0.7,
                vx: (Math.random() - 0.5) * 0.25,
                vy: -Math.random() * 0.28 - 0.06,
                a: Math.random() * 0.45 + 0.15,
            });
        }
    }

    function draw() {
        ctx.clearRect(0, 0, width, height);
        for (const p of particles) {
            p.x += p.vx;
            p.y += p.vy;
            if (p.y < -10) {
                p.y = height + 10;
                p.x = Math.random() * width;
            }
            if (p.x < -10) p.x = width + 10;
            if (p.x > width + 10) p.x = -10;

            ctx.beginPath();
            ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(74, 222, 128, ${p.a})`;
            ctx.fill();
        }
        requestAnimationFrame(draw);
    }

    window.addEventListener("resize", resize);
    init();
    draw();
})();
