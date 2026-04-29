import os

SCAN_PROGRESS_PATH = "/Users/tanishkaagarwal/Downloads/triverse hackathon/frontend/src/components/ScanProgress.jsx"

with open(SCAN_PROGRESS_PATH, "r") as f:
    js = f.read()

# Add ambientParticles generation
ambient_gen = """
    const ambientParticles = Array.from({length: 120}, () => ({
      x: Math.random() * window.innerWidth,
      y: Math.random() * window.innerHeight,
      vx: (Math.random() - 0.5) * 0.8,
      vy: (Math.random() - 0.5) * 0.8 - 0.2,
      size: Math.random() * 1.5 + 0.5,
      alpha: Math.random() * 0.4 + 0.1
    }));
    
    const particles = Array.from({length: 100}, () => ({
"""

js = js.replace("const particles = Array.from({length: 100}, () => ({", ambient_gen)

# Add ambientParticles drawing logic
ambient_draw = """
      // Draw Ambient Particles
      ambientParticles.forEach((p, index) => {
        p.x += p.vx;
        p.y += p.vy;
        
        if (p.x < 0) p.x = canvas.width;
        if (p.x > canvas.width) p.x = 0;
        if (p.y < 0) p.y = canvas.height;
        if (p.y > canvas.height) p.y = 0;
        
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(196,26,26,${p.alpha})`;
        ctx.fill();
        
        // Draw connecting lines to nearby particles
        for (let j = index + 1; j < ambientParticles.length; j++) {
            const p2 = ambientParticles[j];
            const dx = p.x - p2.x;
            const dy = p.y - p2.y;
            const dist = dx * dx + dy * dy;
            
            if (dist < 10000) { // roughly 100px
                ctx.beginPath();
                ctx.moveTo(p.x, p.y);
                ctx.lineTo(p2.x, p2.y);
                ctx.strokeStyle = `rgba(196,26,26,${0.15 * (1 - dist/10000)})`;
                ctx.lineWidth = 0.5;
                ctx.stroke();
            }
        }
      });

      // Draw Orbiting Particles
"""

js = js.replace("// Draw Particles", ambient_draw)

with open(SCAN_PROGRESS_PATH, "w") as f:
    f.write(js)

