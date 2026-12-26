/* Two 3D models of Sm.922 that turn together. Nothing is loaded before the button is pressed. The page is complete without this file.
   A model is a gzip file: length of the head, the head (JSON: v points, i corners, uv = view -> texture), positions in 0.01 mm, directions, view of each
   point (0 to 5, or 6 = made up by the program), corners. All numbers are differences, stored byte plane by byte plane. */
"use strict";
document.addEventListener('DOMContentLoaded', () => {
  const $ = q => document.querySelector(q), say = (en, ru) => { $('#msg').innerHTML = `<span class="en">${en}</span><span class="ru">${ru}</span>`; };
  const view = $('#view'), cv = document.createElement('canvas'), M = {};
  let g, U, ax = .2, ay = -.3, zoom = 1, skin = 0, light = -60, need = true, last = null;
  const VS = `#version 300 es
in vec3 p,n;in vec2 u;in float k;uniform mat3 R;uniform vec3 S;out vec3 N;out vec2 W;flat out float K;
void main(){vec3 q=R*(p/100.);float d=S.z-q.z;gl_Position=vec4(q.xy*S.xy,d*1.02-S.z*.3,d);N=R*n;W=u;K=k;}`;
  const FS = `#version 300 es
precision highp float;in vec3 N;in vec2 W;flat in float K;uniform sampler2D T;uniform float skin;uniform vec3 L;out vec4 o;
void main(){float d=max(dot(normalize(N),normalize(L)),0.);
vec3 c=K>5.5?vec3(.35,.55,.85)*(.2+d):skin>.5?texture(T,W).rgb*(.4+1.05*d):vec3(.93,.77,.66)*(.16+1.15*d);o=vec4(c,1.);}`;

  const start = () => {
    g = cv.getContext('webgl2', {antialias: true});
    if (!g) throw Error('WebGL 2');
    const P = g.createProgram();
    for (const [t, s] of [[g.VERTEX_SHADER, VS], [g.FRAGMENT_SHADER, FS]]) {
      const x = g.createShader(t);
      g.shaderSource(x, s); g.compileShader(x); g.attachShader(P, x);
    }
    ['p', 'n', 'u', 'k'].forEach((a, i) => g.bindAttribLocation(P, i, a));
    g.linkProgram(P);
    if (!g.getProgramParameter(P, g.LINK_STATUS)) throw Error(g.getProgramInfoLog(P));
    g.useProgram(P); g.enable(g.DEPTH_TEST);
    U = Object.fromEntries(['R', 'S', 'L', 'skin'].map(x => [x, g.getUniformLocation(P, x)]));
    view.append(cv);
  };
  const model = async name => {
    const r = await fetch(`depth-networks/sm922-${name}.bin`);
    if (!r.ok) throw Error(r.status);
    const b = new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    const size = new DataView(b.buffer).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + size))), v = h.v;
    let at = 4 + size;
    const p = new Int16Array(v * 3), nn = new Int8Array(v * 3), uv = new Float32Array(v * 2);
    for (let c = 0; c < 3; c++) for (let i = 0, s = 0, o = at + c * v; i < v; i++) p[i * 3 + c] = s = (s + (b[o + i] | b[o + v * 3 + i] << 8)) << 16 >> 16;
    at += v * 6;
    for (let c = 0; c < 3; c++) for (let i = 0, s = 0, o = at + c * v; i < v; i++) nn[i * 3 + c] = s = (s + b[o + i]) << 24 >> 24;
    at += v * 3;
    const k = b.slice(at, at + v); at += v;
    for (let i = 0; i < v; i++) if (k[i] < 6) for (let c = 0; c < 2; c++) { const w = h.uv[k[i]][c]; uv[i * 2 + c] = w[0] * p[i * 3] + w[1] * p[i * 3 + 1] + w[2] * p[i * 3 + 2] + w[3]; }
    const I = new Uint32Array(h.i);
    for (let i = 0, top = 0; i < h.i; i++) { I[i] = top - (b[at + i] | b[at + h.i + i] << 8 | b[at + 2 * h.i + i] << 16); if (I[i] >= top) top = I[i] + 1; }
    const a = g.createVertexArray();
    g.bindVertexArray(a);
    [[p, 3, g.SHORT, false], [nn, 3, g.BYTE, true], [uv, 2, g.FLOAT, false], [k, 1, g.UNSIGNED_BYTE, false]].forEach(([d, n, t, z], i) => {
      g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, d, g.STATIC_DRAW); g.enableVertexAttribArray(i); g.vertexAttribPointer(i, n, t, z, 0, 0);
    });
    g.bindBuffer(g.ELEMENT_ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ELEMENT_ARRAY_BUFFER, I, g.STATIC_DRAW);
    M[name] = {a, n: h.i};
  };
  const texture = async () => {
    const im = new Image();
    im.src = 'depth-networks/sm922-surface.webp';
    await im.decode();
    g.bindTexture(g.TEXTURE_2D, g.createTexture());
    g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, im);
    g.generateMipmap(g.TEXTURE_2D);
  };
  const draw = () => {
    requestAnimationFrame(draw);
    const q = Math.min(2, devicePixelRatio || 1), W = Math.round(view.clientWidth * q), H = Math.round(view.clientHeight * q);
    if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; need = true; }
    if (!need) return;
    need = false;
    g.disable(g.SCISSOR_TEST); g.clearColor(0, 0, 0, 0); g.clear(g.COLOR_BUFFER_BIT | g.DEPTH_BUFFER_BIT); g.enable(g.SCISSOR_TEST);
    const a = Math.cos(ax), b = Math.sin(ax), c = Math.cos(ay), d = Math.sin(ay), t = light * Math.PI / 180, box = view.getBoundingClientRect();
    g.uniformMatrix3fv(U.R, false, [c, b * d, -a * d, 0, a, b, d, -b * c, a * c]);
    g.uniform3f(U.L, Math.sin(t) * .85, Math.cos(t) * .85, .6);
    g.uniform1f(U.skin, skin);
    view.querySelectorAll('figure').forEach(f => {
      const r = f.firstElementChild.getBoundingClientRect(), w = r.width * q | 0, h = r.height * q | 0, m = M[f.dataset.k];
      const x = (r.left - box.left) * q | 0, y = H - (r.bottom - box.top) * q | 0;
      g.viewport(x, y, w, h); g.scissor(x, y, w, h);
      g.uniform3f(U.S, 6.6 * zoom, 6.6 * zoom * w / h, 270);
      g.bindVertexArray(m.a); g.drawElements(g.TRIANGLES, m.n, g.UNSIGNED_INT, 0);
    });
  };

  $('#load').onclick = async () => {
    $('#load').hidden = true;
    say('Loading…', 'Загружаю…');
    try {
      start();
      await Promise.all([texture(), model('v2-large'), model('marigold')]);
      $('#tools').hidden = false;
      say('Drag one, both turn.', 'Тяните любую, повернутся обе.');
      draw();
    } catch (e) {
      $('#load').hidden = false;
      say('The models could not be shown. The browser needs WebGL 2.', 'Не удалось показать модели. Браузеру нужен WebGL 2.');
    }
  };
  view.onpointerdown = e => { last = [e.clientX, e.clientY]; view.setPointerCapture(e.pointerId); };
  view.onpointermove = e => {
    if (!last) return;
    ay += (e.clientX - last[0]) * .008;
    ax = Math.max(-1.55, Math.min(1.55, ax + (e.clientY - last[1]) * .008));
    last = [e.clientX, e.clientY]; need = true;
  };
  view.onpointerup = view.onpointercancel = () => { last = null; };
  document.querySelectorAll('[data-v]').forEach(b => { b.onclick = () => { [ax, ay] = b.dataset.v.split(',').map(Number); zoom = 1; need = true; }; });
  document.querySelectorAll('[data-zoom]').forEach(b => { b.onclick = () => { zoom = Math.max(.6, Math.min(6, zoom * b.dataset.zoom)); need = true; }; });
  $('#skin').onclick = e => { skin = 1 - skin; e.currentTarget.setAttribute('aria-pressed', !!skin); need = true; };
  $('#light').oninput = e => { light = +e.target.value; need = true; };
  if (location.hash === '#sm922-3d') $('#load').click();
});
