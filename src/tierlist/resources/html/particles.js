(function () {
  "use strict";

  var reduce = window.matchMedia && window.matchMedia(
    "(prefers-reduced-motion: reduce)"
  ).matches;
  if (reduce) {
    return;
  }

  var canvas = document.getElementById("particles");
  if (!canvas || !canvas.getContext) {
    return;
  }

  var context = canvas.getContext("2d");
  var particles = [];
  var COUNT = 28;
  var DRIFT = 0.35;

  function resize() {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
  }

  function spawn() {
    return {
      x: Math.random() * canvas.width,
      y: Math.random() * canvas.height,
      r: 1 + Math.random() * 2,
      vx: (Math.random() - 0.5) * DRIFT,
      vy: (Math.random() - 0.5) * DRIFT,
      alpha: 0.15 + Math.random() * 0.3
    };
  }

  function frame() {
    context.clearRect(0, 0, canvas.width, canvas.height);
    particles.forEach(function (p) {
      p.x += p.vx;
      p.y += p.vy;
      if (p.x < 0) { p.x = canvas.width; }
      if (p.x > canvas.width) { p.x = 0; }
      if (p.y < 0) { p.y = canvas.height; }
      if (p.y > canvas.height) { p.y = 0; }
      context.beginPath();
      context.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      context.fillStyle = "rgba(215, 153, 33, " + p.alpha + ")";
      context.fill();
    });
    window.requestAnimationFrame(frame);
  }

  window.addEventListener("resize", resize);
  resize();
  for (var i = 0; i < COUNT; i += 1) {
    particles.push(spawn());
  }
  frame();
})();
