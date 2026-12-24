"""
Lightweight interactive 3D Voxel Career Compass component.
Cheerful, custom-crafted daylight aesthetic with Three.js and 2.5D Canvas fallback.
"""

from __future__ import annotations

import html


def build_3d_voxel_hero_html(active_career: str | None = None, phase: str = "onboarding") -> str:
    """Return self-contained HTML for the interactive 3D voxel stage header."""
    title_text = html.escape(active_career) if active_career else "Temukan Jalur Karier IT yang Cocok Untukmu"
    if phase == "recommended" and active_career:
        subtitle_text = "Jalur aktif terkunci. Jelajahi Skill, Quest Roadmap 4 Tahap, Portfolio, dan Persiapan Perusahaan di bawah."
        stage_idx = 3
    elif phase == "awaiting_clarification":
        subtitle_text = "Sedikit lagi! Jawab pertanyaan singkat di bawah agar kompas karier mengunci arah yang paling pas."
        stage_idx = 1
    else:
        subtitle_text = "Ceritakan minat atau teknologi favoritmu, atau putar kompas 3D di kanan untuk melihat 4 tahap perjalanan."
        stage_idx = 0

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>3D Career Compass</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=JetBrains+Mono:wght@600;700&display=swap" rel="stylesheet" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "Plus Jakarta Sans", "Segoe UI", system-ui, -apple-system, sans-serif;
    background: transparent;
    color: #18202C;
    overflow: hidden;
  }}
  .hero-shell {{
    display: grid;
    grid-template-columns: 1.4fr 1fr;
    align-items: center;
    gap: 20px;
    height: 190px;
    padding: 20px 24px;
    background: #FFFFFF;
    border: 1.5px solid #D8CEB8;
    border-radius: 20px;
    box-shadow: 0 4px 0 #E7DFCC, 0 10px 24px rgba(24, 32, 44, 0.06);
    transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
  }}
  .hero-shell:hover {{
    transform: translateY(-2px);
    border-color: #2563EB;
    box-shadow: 0 6px 0 #D0E1FD, 0 14px 28px rgba(37, 99, 235, 0.10);
  }}
  .hero-kicker {{
    display: inline-block;
    font-family: "JetBrains Mono", ui-monospace, monospace;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.04em;
    padding: 4px 10px;
    background: #FEF3C7;
    color: #18202C;
    border: 1px solid #F59E0B;
    border-radius: 8px;
    margin-bottom: 10px;
  }}
  .hero-title {{
    font-size: 21px;
    font-weight: 800;
    line-height: 1.25;
    color: #18202C;
    margin-bottom: 6px;
  }}
  .hero-sub {{
    font-size: 13.5px;
    line-height: 1.5;
    color: #4A5568;
    max-width: 470px;
  }}
  .quest-dots {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    margin-top: 12px;
  }}
  .q-step {{
    font-family: "JetBrains Mono", ui-monospace, monospace;
    font-size: 11px;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 8px;
    border: 1px solid #EAE3D2;
    background: #FFFBF2;
    color: #4A5568;
  }}
  .q-step.active {{
    background: #2563EB;
    border-color: #2563EB;
    color: #FFFFFF;
  }}
  .q-step.done {{
    background: #0B7A43;
    border-color: #0B7A43;
    color: #FFFFFF;
  }}
  .canvas-wrap {{
    position: relative;
    width: 100%;
    height: 152px;
    background: #F4F7FB;
    border: 1.5px solid #C8D8F0;
    border-radius: 14px;
    overflow: hidden;
    cursor: grab;
    box-shadow: inset 0 2px 6px rgba(37, 99, 235, 0.06);
  }}
  .canvas-wrap:active {{ cursor: grabbing; }}
  #voxelCanvas {{
    width: 100%;
    height: 100%;
    display: block;
  }}
  .pause-btn {{
    position: absolute;
    bottom: 7px;
    left: 9px;
    font-family: "JetBrains Mono", ui-monospace, monospace;
    font-size: 10px;
    font-weight: 700;
    color: #18202C;
    background: #FFFFFF;
    padding: 3px 8px;
    border-radius: 6px;
    border: 1px solid #C8D8F0;
    cursor: pointer;
  }}
  .pause-btn:hover {{
    border-color: #2563EB;
    color: #2563EB;
  }}
  .drag-hint {{
    position: absolute;
    bottom: 7px;
    right: 9px;
    font-family: "JetBrains Mono", ui-monospace, monospace;
    font-size: 10px;
    color: #4A5568;
    background: rgba(255, 255, 255, 0.92);
    padding: 2px 7px;
    border-radius: 6px;
    border: 1px solid #DCE6F5;
    pointer-events: none;
  }}
  @media (prefers-reduced-motion: reduce) {{
    .hero-shell {{ transition: none; }}
  }}
  @media (max-width: 640px) {{
    .hero-shell {{
      grid-template-columns: 1fr;
      height: auto;
      padding: 16px;
    }}
    .canvas-wrap {{ height: 120px; }}
    .hero-title {{ font-size: 18px; }}
  }}
</style>
</head>
<body>
<div class="hero-shell" role="region" aria-label="Panel 3D Kompas Karier IT">
  <div>
    <span class="hero-kicker">CAREER QUEST • 12 JALUR KARIER IT</span>
    <div class="hero-title">{title_text}</div>
    <div class="hero-sub">{subtitle_text}</div>
    <div class="quest-dots" aria-label="Progres Sesi">
      <span class="q-step {'done' if stage_idx >= 1 else 'active'}">01 Minat</span>
      <span class="q-step {'done' if stage_idx >= 3 else ('active' if stage_idx == 1 else '')}">02 Klasifikasi</span>
      <span class="q-step {'active' if stage_idx >= 3 else ''}">03 Roadmap</span>
    </div>
  </div>
  <div class="canvas-wrap" id="stageBox" title="Seret atau klik untuk memutar objek 3D">
    <canvas id="voxelCanvas" aria-label="Visualisasi 3D Voxel Langkah Belajar IT"></canvas>
    <button type="button" class="pause-btn" id="toggleSpin" aria-label="Jeda atau putar animasi 3D">Jeda 3D</button>
    <span class="drag-hint">3D • seret untuk putar</span>
  </div>
</div>

<script>
(function() {{
  const box = document.getElementById("stageBox");
  const canvas = document.getElementById("voxelCanvas");
  const toggleBtn = document.getElementById("toggleSpin");
  const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let rotY = 0.65, rotX = 0.45, dragging = false, lastX = 0, lastY = 0;
  let autoSpin = !prefersReduced;
  if (!autoSpin) toggleBtn.textContent = "Putar 3D";

  toggleBtn.addEventListener("pointerdown", (e) => e.stopPropagation());
  toggleBtn.addEventListener("click", (e) => {{
    e.stopPropagation();
    autoSpin = !autoSpin;
    toggleBtn.textContent = autoSpin ? "Jeda 3D" : "Putar 3D";
  }});

  box.addEventListener("pointerdown", (e) => {{
    dragging = true; lastX = e.clientX; lastY = e.clientY;
  }});
  window.addEventListener("pointerup", () => {{ dragging = false; }});
  window.addEventListener("pointermove", (e) => {{
    if (!dragging) return;
    rotY += (e.clientX - lastX) * 0.012;
    rotX = Math.max(-0.5, Math.min(1.1, rotX + (e.clientY - lastY) * 0.01));
    lastX = e.clientX; lastY = e.clientY;
  }});

  function start2DFallback() {{
    const ctx = canvas.getContext("2d");
    const voxels = [
      {{ x: -1.5, y: -0.6, z: 0.4, c: "#2563EB", s: 0.9 }},
      {{ x: -0.5, y: -0.2, z: -0.2, c: "#0B7A43", s: 1.0 }},
      {{ x:  0.5, y:  0.2, z:  0.3, c: "#F59E0B", s: 1.1 }},
      {{ x:  1.5, y:  0.6, z: -0.2, c: "#C9401A", s: 0.95 }},
    ];
    function draw() {{
      const dpr = window.devicePixelRatio || 1;
      const w = box.clientWidth, h = box.clientHeight;
      if (canvas.width !== w * dpr || canvas.height !== h * dpr) {{
        canvas.width = w * dpr; canvas.height = h * dpr;
      }}
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, w, h);
      if (!dragging && autoSpin) rotY += 0.008;

      const cx = w / 2, cy = h / 2 + 6, scale = Math.min(w, h) * 0.19;
      const cosY = Math.cos(rotY), sinY = Math.sin(rotY);
      const projected = voxels.map((v, idx) => {{
        const bob = prefersReduced ? 0 : Math.sin(rotY * 2 + idx) * 0.12;
        const rx = v.x * cosY - v.z * sinY;
        const rz = v.x * sinY + v.z * cosY;
        const px = cx + rx * scale;
        const py = cy - (v.y + bob) * scale + rz * scale * 0.35;
        return {{ px, py, rz, c: v.c, size: v.s * scale * 0.58 }};
      }}).sort((a, b) => a.rz - b.rz);

      for (const b of projected) {{
        const s = b.size;
        ctx.lineWidth = 1.4;
        ctx.strokeStyle = "#18202C";
        ctx.fillStyle = b.c;
        ctx.beginPath();
        ctx.moveTo(b.px, b.py - s * 0.9);
        ctx.lineTo(b.px + s, b.py - s * 0.4);
        ctx.lineTo(b.px, b.py + s * 0.1);
        ctx.lineTo(b.px - s, b.py - s * 0.4);
        ctx.closePath();
        ctx.fill(); ctx.stroke();
        ctx.fillStyle = b.c;
        ctx.globalAlpha = 0.85;
        ctx.beginPath();
        ctx.moveTo(b.px - s, b.py - s * 0.4);
        ctx.lineTo(b.px, b.py + s * 0.1);
        ctx.lineTo(b.px, b.py + s * 1.0);
        ctx.lineTo(b.px - s, b.py + s * 0.5);
        ctx.closePath();
        ctx.fill(); ctx.globalAlpha = 1; ctx.stroke();
        ctx.fillStyle = "#FFFBF2";
        ctx.beginPath();
        ctx.moveTo(b.px + s, b.py - s * 0.4);
        ctx.lineTo(b.px, b.py + s * 0.1);
        ctx.lineTo(b.px, b.py + s * 1.0);
        ctx.lineTo(b.px + s, b.py + s * 0.5);
        ctx.closePath();
        ctx.fill(); ctx.stroke();
      }}
      requestAnimationFrame(draw);
    }}
    requestAnimationFrame(draw);
  }}

  const s = document.createElement("script");
  s.src = "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js";
  s.onload = () => {{
    try {{
      const THREE = window.THREE;
      const renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, alpha: true }});
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(36, box.clientWidth / box.clientHeight, 0.1, 100);
      camera.position.set(0, 1.4, 6.2);
      camera.lookAt(0, 0, 0);

      scene.add(new THREE.AmbientLight(0xffffff, 0.9));
      const dir = new THREE.DirectionalLight(0xffffff, 0.7);
      dir.position.set(4, 6, 5);
      scene.add(dir);

      const group = new THREE.Group();
      const specs = [
        {{ pos: [-1.6, -0.45, 0.2], size: [0.85, 0.85, 0.85], color: 0x2563EB }},
        {{ pos: [-0.55, -0.1, -0.25], size: [0.9, 1.1, 0.9], color: 0x0B7A43 }},
        {{ pos: [0.55, 0.25, 0.25], size: [0.95, 1.35, 0.95], color: 0xF59E0B }},
        {{ pos: [1.6, 0.55, -0.15], size: [0.85, 1.6, 0.85], color: 0xC9401A }},
      ];
      const meshes = [];
      for (const sp of specs) {{
        const geo = new THREE.BoxGeometry(...sp.size);
        const mat = new THREE.MeshStandardMaterial({{ color: sp.color, roughness: 0.42, metalness: 0.04 }});
        const mesh = new THREE.Mesh(geo, mat);
        mesh.position.set(...sp.pos);
        const edges = new THREE.EdgesGeometry(geo);
        const line = new THREE.LineSegments(edges, new THREE.LineBasicMaterial({{ color: 0x18202C, transparent: true, opacity: 0.35 }}));
        mesh.add(line);
        group.add(mesh);
        meshes.push({{ mesh, baseY: sp.pos[1] }});
      }}
      scene.add(group);

      let t = 0;
      function animate() {{
        const w = box.clientWidth, h = box.clientHeight;
        renderer.setSize(w, h, false);
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        if (!dragging && autoSpin) {{
          rotY += 0.006;
          t += 0.03;
          meshes.forEach((m, i) => {{
            m.mesh.position.y = m.baseY + Math.sin(t + i * 0.9) * 0.09;
          }});
        }}
        group.rotation.y = rotY;
        group.rotation.x = rotX * 0.35;
        renderer.render(scene, camera);
        requestAnimationFrame(animate);
      }}
      animate();
    }} catch (e) {{
      start2DFallback();
    }}
  }};
  s.onerror = start2DFallback;
  document.head.appendChild(s);
}})();
</script>
</body>
</html>
"""
