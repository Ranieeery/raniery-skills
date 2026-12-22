// Peças prontas para a cena. Cole no começo do bloco CENA da base.html só as que for usar (cada uma diz do que depende).
// Coordenadas em px da tela. Aplique centro e escala antes: CX + S * x, CY + S * y.

// ---------- 1. tapar o que está atrás ----------
// r, g, b já multiplicados pela cobertura c (0 a 1). Apaga também as estrelas atrás do corpo.
function tapa(k, c, r, g, b){ const l = 1 - c; dR[k] = dR[k] * l + r; dG[k] = dG[k] * l + g; dB[k] = dB[k] * l + b; sR[k] *= l; sG[k] *= l; sB[k] *= l; }

// ---------- 2. forma por fórmula, 9 amostras por célula (usa 1) ----------
// cor(x, y) preenche cR, cG, cB e devolve a opacidade, de 0 a 1.
let cR = 0, cG = 0, cB = 0;
function area(x0, y0, x1, y1, cor){
  const i0 = Math.max(0, Math.floor((x0 - OX) / CW)), i1 = Math.min(COLS - 1, Math.floor((x1 - OX) / CW)), j0 = Math.max(0, Math.floor((y0 - OY) / CH)), j1 = Math.min(ROWS - 1, Math.floor((y1 - OY) / CH));
  for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { let r = 0, g = 0, b = 0, c = 0;
    for (let n = 0; n < 9; n++) { const a = cor(OX + (i + (n % 3 + 0.5) / 3) * CW, OY + (j + ((n / 3 | 0) + 0.5) / 3) * CH); if (a <= 0) continue; r += cR * a; g += cG * a; b += cB * a; c += a; }
    if (c > 0) tapa(j * COLS + i, c / 9, r / 9, g / 9, b / 9); }
}
// ---------- 3. esfera (usa 2): cor(nx, ny, nz) recebe a normal e preenche cR, cG, cB ----------
function esfera(x0, y0, R, cor){ area(x0 - R, y0 - R, x0 + R, y0 + R, (X, Y) => { const x = (X - x0) / R, y = (Y - y0) / R, d = x * x + y * y; if (d >= 1) return 0; cor(x, y, Math.sqrt(1 - d)); return Math.min(1, (1 - Math.sqrt(d)) * R / 3 + 0.35); }); }

// ---------- 4. sólidos feitos de pontos (usa 1): some vários e chame assenta() uma vez por grupo ----------
// w = área que o ponto representa / AREA. Pontos a cada 3 px: 9 / AREA.
const qR = novo(), qG = novo(), qB = novo(), qW = novo();
function solido(x, y, w, r, g, b){ let u = (x - OX) / CW - 0.5, v = (y - OY) / CH - 0.5; if (!(u >= 0 && v >= 0 && u < COLS - 1 && v < ROWS - 1)) return;
  const i = u | 0, j = v | 0; u -= i; v -= j;
  for (let n = 0; n < 4; n++) { const k = j * COLS + i + (n & 1) + (n >> 1) * COLS, p = (n & 1 ? u : 1 - u) * (n >> 1 ? v : 1 - v) * w; qW[k] += p; qR[k] += p * r; qG[k] += p * g; qB[k] += p * b; } }
function assenta(){ for (let k = 0; k < NC; k++) { const w = qW[k]; if (w === 0) continue; const c = Math.min(1, w * 1.1), f = c / w; tapa(k, c, qR[k] * f, qG[k] * f, qB[k] * f); qW[k] = qR[k] = qG[k] = qB[k] = 0; } }   // zera sempre: resto aqui vaza para o próximo quadro

// ---------- 5. figura desenhada com canvas 2D vira lista de pontos (para usar com 4) ----------
// desenho(g) desenha numa tela de w x h. Devolve [x, y, opacidade, r, g, b, ...] com a origem no centro. Chame uma vez, ao abrir.
function figura(w, h, passo, desenho){ const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }); g.lineCap = g.lineJoin = 'round'; desenho(g);
  const d = g.getImageData(0, 0, w, h).data, p = []; for (let y = passo >> 1; y < h; y += passo) for (let x = passo >> 1; x < w; x += passo) { const o = (y * w + x) * 4; if (d[o + 3] > 40) p.push(x - w / 2, y - h / 2, d[o + 3] / 255, Math.pow(d[o] / 255, 1.5), Math.pow(d[o + 1] / 255, 1.5), Math.pow(d[o + 2] / 255, 1.5)); } return p; }

// ---------- 6. corpo orgânico: esferas numa malha 3x mais fina, com profundidade (usa 1 e 2) ----------
// limpaMalha(caixa) -> várias bola(...) -> assentaMalha(cor). Serve para bicho, membro, rocha: esferas próximas viram um tubo liso.
// cor(k, x, y) lê mX, mY, mN (normal), mZ (altura), mS e mQ (o que você guardou) no ponto k e preenche cR, cG, cB.
const MX = COLS * 3, MY = ROWS * 3, PX = CW / 3, PY = CH / 3, [mA, mZ, mX, mY, mN, mS, mQ] = Array.from({ length: 7 }, () => new Float32Array(MX * MY)), CAIXA = [0, 0, 0, 0];
function limpaMalha(x0, y0, x1, y1){ const c = CAIXA; c[0] = Math.max(0, Math.floor((x0 - OX) / CW)); c[1] = Math.max(0, Math.floor((y0 - OY) / CH)); c[2] = Math.min(COLS - 1, Math.floor((x1 - OX) / CW)); c[3] = Math.min(ROWS - 1, Math.floor((y1 - OY) / CH));
  if (c[2] < c[0]) return; for (let j = c[1] * 3; j < c[3] * 3 + 3; j++) { mA.fill(0, j * MX + c[0] * 3, j * MX + c[2] * 3 + 3); mZ.fill(-1e9, j * MX + c[0] * 3, j * MX + c[2] * 3 + 3); } }
function bola(x, y, z, r, s, q){ const c = CAIXA, a = Math.max(c[0] * 3, Math.ceil((x - r - 2 - OX) / PX - 0.5)), b = Math.min(c[2] * 3 + 2, Math.floor((x + r + 2 - OX) / PX - 0.5)), e = Math.max(c[1] * 3, Math.ceil((y - r - 2 - OY) / PY - 0.5)), f = Math.min(c[3] * 3 + 2, Math.floor((y + r + 2 - OY) / PY - 0.5));
  for (let j = e; j <= f; j++) { const v = OY + (j + 0.5) * PY - y; for (let i = a; i <= b; i++) { const u = OX + (i + 0.5) * PX - x, h2 = u * u + v * v, h = Math.sqrt(h2), al = Math.min(1, (r - h) / 3.6 + 0.5); if (al <= 0) continue;
    const k = j * MX + i, w = Math.sqrt(Math.max(0, r * r - h2)); if (al > mA[k]) mA[k] = al; if (z + w > mZ[k]) { const n = Math.max(r, h); mZ[k] = z + w; mX[k] = u / n; mY[k] = v / n; mN[k] = w / n; mS[k] = s; mQ[k] = q; } } } }
function assentaMalha(cor){ const c = CAIXA; for (let j = c[1]; j <= c[3]; j++) for (let i = c[0]; i <= c[2]; i++) { let r = 0, g = 0, b = 0, t = 0;
  for (let n = 0; n < 9; n++) { const mi = i * 3 + n % 3, mj = j * 3 + (n / 3 | 0), k = mj * MX + mi, a = mA[k]; if (a <= 0) continue; cor(k, OX + (mi + 0.5) * PX, OY + (mj + 0.5) * PY); r += cR * a; g += cG * a; b += cB * a; t += a; }
  if (t > 0) tapa(j * COLS + i, t / 9, r / 9, g / 9, b / 9); } }

// ---------- 7. seno por tabela, para laços grandes (x maior que -400) ----------
const tSen = new Float32Array(4097); for (let i = 0; i <= 4096; i++) tSen[i] = Math.sin(i / 4096 * TAU);
function sen(x){ x = (x / TAU + 64) * 4096; const i = x | 0, k = i & 4095; return tSen[k] + (tSen[k + 1] - tSen[k]) * (x - i); }
