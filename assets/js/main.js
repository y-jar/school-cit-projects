const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

function setupParticles() {
    const canvas = document.getElementById("particles");
    if (!canvas) return;

    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const COUNT = 34;
    let width = 0;
    let height = 0;
    let animationId = 0;
    let particles = [];

    function makeParticles() {
        particles = Array.from({ length: COUNT }, () => ({
            x: Math.random() * width,
            y: Math.random() * height,
            r: Math.random() * 1.4 + 1,
            dx: (Math.random() - 0.5) * 0.22,
            dy: (Math.random() - 0.5) * 0.22,
            o: Math.random() * 0.1 + 0.07,
        }));
    }

    function resize() {
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        width = window.innerWidth;
        height = window.innerHeight;
        canvas.width = Math.round(width * dpr);
        canvas.height = Math.round(height * dpr);
        canvas.style.width = `${width}px`;
        canvas.style.height = `${height}px`;
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        makeParticles();
        drawFrame();
    }

    function drawFrame() {
        ctx.clearRect(0, 0, width, height);
        for (const particle of particles) {
            ctx.beginPath();
            ctx.arc(particle.x, particle.y, particle.r, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(215, 153, 33, ${particle.o})`;
            ctx.fill();
        }
    }

    function tick() {
        for (const particle of particles) {
            particle.x += particle.dx;
            particle.y += particle.dy;

            if (particle.x < -4) particle.x = width + 4;
            if (particle.x > width + 4) particle.x = -4;
            if (particle.y < -4) particle.y = height + 4;
            if (particle.y > height + 4) particle.y = -4;
        }
        drawFrame();
        animationId = window.requestAnimationFrame(tick);
    }

    function start() {
        if (animationId || reducedMotion.matches || document.hidden) return;
        animationId = window.requestAnimationFrame(tick);
    }

    function stop() {
        if (!animationId) return;
        window.cancelAnimationFrame(animationId);
        animationId = 0;
    }

    resize();
    window.addEventListener("resize", resize, { passive: true });

    document.addEventListener("visibilitychange", () => {
        if (document.hidden) {
            stop();
        } else {
            start();
        }
    });

    const handleMotionChange = () => {
        if (reducedMotion.matches) {
            stop();
            drawFrame();
        } else {
            start();
        }
    };

    if (typeof reducedMotion.addEventListener === "function") {
        reducedMotion.addEventListener("change", handleMotionChange);
    } else if (typeof reducedMotion.addListener === "function") {
        reducedMotion.addListener(handleMotionChange);
    }

    start();
}

setupParticles();
