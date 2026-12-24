"""
Lightweight interactive 3D Voxel Career Compass component for Streamlit.
Inspired by tactile 3D/voxel campus aesthetics (GDGoC IPB) with warm daylight colors.
Includes automatic HTML5 2.5D isometric fallback when WebGL or CDN is unavailable.
"""

from __future__ import annotations

import html


def build_3d_voxel_hero_html(active_career: str | None = None, phase: str = "onboarding") -> str:
    """Return self-contained HTML for the interactive 3D voxel stage header."""
    title_text = html.escape(active_career) if active_career else "IT CareerPath Explorer"
    if phase == "recommended" and active_career:
        subtitle_text = "Jalur aktif: jelajahi Skill, Quest Roadmap 4 Tahap, dan Portfolio di bawah."
        stage_idx = 3
    elif phase == "awaiting_clarification":
        subtitle_text = "Tahap kalibrasi: jawab 1-2 pertanyaan agar kompas karier mengunci target tepat."
        stage_idx = 1
    else:
        subtitle_text = "Seret objek 3D di kanan atau tulis minatmu untuk memetakan jalur karier IT."
        stage_idx = 0

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>3D Career Compass</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: "Plus Jakarta Sans", "Segoe UI", system-ui, -apple-system, sans-serif;
    background: transparent;
    color: #1E242B;
    overflow: hidden;
  }}
  .hero-shell {{
    display: grid;
    grid-template-columns: 1.35fr 1fr;
    align-items: center;
    gap: 18px;
    height: 184px;
    padding: 18px 24px;
    background: #FFFFFF;
    border: 1px solid #E2E0D8;
    border-radius: 16px;
    box-shadow: 0 4px 16px rgba(30, 36, 43, 0.05);
  }}
  .hero-kicker {{
    display: inline-block;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.04em;
    padding: 4px 10px;
    background: #FEF7E0;
    color: #1E242B;
    border: 1px solid #F4B400;
    border-radius: 8px;
    margin-bottom: 8px;
  }}
  .hero-title {{
    font-size: 21px;
    font-weight: 700;
    line-height: 1.25;
    color: #1E242B;
    margin-bottom: 6px;
  }}
  .hero-sub {{
    font-size: 13.5px;
    line-height: 1.5;
    color: #4B5563;
    max-width: 460px;
  }}
  .quest-dots {{
    display: flex;
    align-items: center;
    gap: 8px;
    margin-top: 12px;
  }}
  .q-step {{
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 11px;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 8px;
    border: 1px solid #E2E0D8;
    background: #F7F5F0;
    color: #4B5563;
  }}
  .q-step.active {{
    background: #1A73E8;
    border-color: #1A73E8;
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
    height: 148px;
    background: #F7F5F0;
    border: 1px solid #E2E0D8;
    border-radius: 12px;
    overflow: hidden;
    cursor: grab;
  }}
  .canvas-wrap:active {{ cursor: grabbing; }}
  #voxelCanvas {{
    width: 100%;
    height: 100%;
    display: block;
  }}
  .drag-hint {{
    position: absolute;
    bottom: 6px;
    right: 8px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 10px;
    color: #4B5563;
    background: rgba(247, 245, 240, 0.9);
    padding: 2px 6px;
    border-radius: 4px;
    pointer-events: none;
  }}
  @media (max-width: 640px) {{
    .hero-shell {{
      grid-template-columns: 1fr;
      height: auto;
      padding: 14px 16px;
    }}
    .canvas-wrap {{ height: 120px; }}
    .hero-title {{ font-size: 18px; }}
  }}
</style>
</head>
<body>
<div class="hero-shell" role="region" aria-label="Panel 3D Kompas Karier IT">
  <div>
    <span class="hero-kicker">STAGE QUEST • 12 JALUR KARIER IT</span>
    <div class="hero-title">{title_text}</div>
    <div class="hero-sub">{subtitle_text}</div>
    <div class="quest-dots" aria-label="Progres Sesi">
      <span class="q-step {'done' if stage_idx >= 1 else 'active'}">01 Minat</span>
      <span class="q-step {'done' if stage_idx >= 3 else ('active' if stage_idx == 1 else '')}">02 Klasifikasi</span>
      <span class="q-step {'active' if stage_idx >= 3 else ''}">03 Roadmap</span>
    </div>
  </div>
  <div class="canvas-wrap" id="stageBox" title="Seret untuk memutar objek 3D">
    <canvas id="voxelCanvas" aria-label="Visualisasi 3D Voxel Langkah Belajar IT"></canvas>
    <span class="drag-hint">3D • seret untuk putar</span>
  </div>
</div>

<script>
(function() {{
  const box = document.getElementById("stageBox");
  const canvas = document.getElementById("voxelCanvas");
  const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let rotY = 0.65, rotX = 0.45, dragging = false, lastX = 0, lastY = 0;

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
      {{ x: -1.5, y: -0.6, z: 0.4, c: "#1A73E8", s: 0.9 }},
      {{ x: -0.5, y: -0.2, z: -0.2, c: "#0B7A43", s: 1.0 }},
      {{ x:  0.5, y:  0.2, z:  0.3, c: "#F4B400", s: 1.1 }},
      {{ x:  1.5, y:  0.6, z: -0.2, c: "#1E242B", s: 0.95 }},
    ];
    function draw() {{
      const dpr = window.devicePixelRatio || 1;
      const w = box.clientWidth, h = box.clientHeight;
      if (canvas.width !== w * dpr || canvas.height !== h * dpr) {{
        canvas.width = w * dpr; canvas.height = h * dpr;
      }}
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, w, h);
      if (!dragging && !prefersReduced) rotY += 0.008;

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
        ctx.lineWidth = 1.8;
        ctx.strokeStyle = "#1E242B";
        // Top diamond
        ctx.fillStyle = b.c;
        ctx.beginPath();
        ctx.moveTo(b.px, b.py - s * 0.9);
        ctx.lineTo(b.px + s, b.py - s * 0.4);
        ctx.lineTo(b.px, b.py + s * 0.1);
        ctx.lineTo(b.px - s, b.py - s * 0.4);
        ctx.closePath();
        ctx.fill(); ctx.stroke();
        // Left face
        ctx.fillStyle = b.c;
        ctx.globalAlpha = 0.85;
        ctx.beginPath();
        ctx.moveTo(b.px - s, b.py - s * 0.4);
        ctx.lineTo(b.px, b.py + s * 0.1);
        ctx.lineTo(b.px, b.py + s * 1.0);
        ctx.lineTo(b.px - s, b.py + s * 0.5);
        ctx.closePath();
        ctx.fill(); ctx.globalAlpha = 1; ctx.stroke();
        // Right face
        ctx.fillStyle = "#EFECE4";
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

  // Try Three.js WebGL first; if offline or blocked, fall back seamlessly to 2.5D Isometric Canvas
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

      scene.add(new THREE.AmbientLight(0xffffff, 0.85));
      const dir = new THREE.DirectionalLight(0xffffff, 0.75);
      dir.position.set(4, 6, 5);
      scene.add(dir);

      const group = new THREE.Group();
      const specs = [
        {{ pos: [-1.6, -0.45, 0.2], size: [0.85, 0.85, 0.85], color: 0x1A73E8 }},
        {{ pos: [-0.55, -0.1, -0.25], size: [0.9, 1.1, 0.9], color: 0x0B7A43 }},
        {{ pos: [0.55, 0.25, 0.25], size: [0.95, 1.35, 0.95], color: 0xF4B400 }},
        {{ pos: [1.6, 0.55, -0.15], size: [0.85, 1.6, 0.85], color: 0x1E242B }},
      ];
      const meshes = [];
      for (const sp of specs) {{
        const geo = new THREE.BoxGeometry(...sp.size);
        const mat = new THREE.MeshStandardMaterial({{ color: sp.color, roughness: 0.45, metalness: 0.05 }});
        const mesh = new THREE.Mesh(geo, mat);
        mesh.position.set(...sp.pos);
        const edges = new THREE.EdgesGeometry(geo);
        const line = new THREE.LineSegments(edges, new THREE.LineBasicMaterial({{ color: 0x1E242B }}));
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
        if (!dragging && !prefersReduced) {{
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
