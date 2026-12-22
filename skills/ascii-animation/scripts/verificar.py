#!/usr/bin/env python3
"""Confere uma animação ASCII em HTML num navegador sem janela (Chrome, Edge ou Chromium). Só usa a biblioteca padrão.

uso: python verificar.py cena.html [--dur 8] [--fps 30] [--query "cx=540&cy=600&s=1"] [--tira tira.png] [--foto foto.png --em 1.3] [--ms 30]

A página precisa de um <canvas> e de window.desenhar(t). Sai com código 1 se algo falhar.
--dur e --fps são lidos do arquivo (DUR = 8, FPS = 30) quando não vierem na linha de comando.
"""
import argparse
import base64
import html
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ANTES = """<script>window.__raf=[];window.requestAnimationFrame=function(f){window.__raf.push(f);return window.__raf.length};
window.__erros=[];window.onerror=function(m,a,l){window.__erros.push(m+' (linha '+l+')')};</script>"""

DEPOIS = r"""<script>(function(){
const DUR=__DUR__,FPS=__FPS__,N=Math.round(DUR*FPS),r={erros:window.__erros};
function fim(){const p=document.createElement('pre');p.id='__saida';p.textContent=JSON.stringify(r);document.body.appendChild(p)}
try{
const c=document.querySelector('canvas');
if(!c||typeof window.desenhar!=='function'){r.falta=!c?'canvas':'window.desenhar';return fim()}
const g=c.getContext('2d'),W=c.width,H=c.height;r.tela=[W,H];
const cheio=()=>new Uint32Array(g.getImageData(0,0,W,H).data.buffer);
const igual=(a,b)=>{for(let i=0;i<a.length;i++)if(a[i]!==b[i])return false;return true};
// a primeira chamada tem de pausar o automático; o mesmo t tem de dar a mesma imagem
desenhar(DUR*0.37);const a=cheio();
const fila=window.__raf.splice(0);for(const f of fila)f(performance.now()+1234);
r.pausa=igual(a,cheio());
desenhar(DUR*0.81);desenhar(DUR*0.05);desenhar(DUR*0.37);r.deterministico=igual(a,cheio());
desenhar(0);const z=cheio();desenhar(DUR);r.fecha=igual(z,cheio());
// todos os quadros, reduzidos a 1/4, para medir quanto muda de um para o outro
const w=W>>2,h=H>>2,m=document.createElement('canvas');m.width=w;m.height=h;const mg=m.getContext('2d',{willReadFrequently:true});
const F=[],tempos=[],aceso=[];
for(let i=0;i<N;i++){const t0=performance.now();desenhar(i/FPS);tempos.push(performance.now()-t0);
 mg.drawImage(c,0,0,w,h);const d=mg.getImageData(0,0,w,h).data,l=new Uint8Array(w*h);let n=0;
 for(let k=0;k<l.length;k++){l[k]=(d[k*4]*3+d[k*4+1]*6+d[k*4+2])/10;if(l[k]>24)n++}
 F.push(l);aceso.push(n/l.length)}
const dif=(a,b)=>{let s=0;for(let k=0;k<a.length;k++)s+=Math.abs(a[k]-b[k]);return s/a.length};
r.passo=F.map((f,i)=>dif(f,F[(i+1)%N]));      // o último é a emenda: quadro N-1 -> 0
// por região (12 x 15): quanto muda em 1 quadro e em 2 quadros, somado no loop
const GX=12,GY=15,r1=new Float64Array(GX*GY),r2=new Float64Array(GX*GY);
for(let i=0;i<N;i+=2){const a=F[i],b=F[(i+1)%N],d=F[(i+2)%N];
 for(let y=0,k=0;y<h;y++){const ty=(y*GY/h|0)*GX;for(let x=0;x<w;x++,k++){const q=ty+(x*GX/w|0);r1[q]+=Math.abs(a[k]-b[k]);r2[q]+=Math.abs(a[k]-d[k])}}}
const porQuadro=w*h/(GX*GY)*(N/2);r.regioes=Array.from(r1,(v,q)=>[v/porQuadro,r2[q]/(v||1)]);
r.tempos=tempos;r.aceso=aceso;
const q=8,s=document.createElement('canvas'),e=0.35;s.width=Math.round(W*e)*4;s.height=Math.round(H*e)*2;const sg=s.getContext('2d');
for(let i=0;i<q;i++){desenhar(i*DUR/q);sg.drawImage(c,(i%4)*s.width/4,(i>>2)*s.height/2,s.width/4,s.height/2)}
r.tira=s.toDataURL('image/png');
if(__EM__!==null){desenhar(__EM__);r.foto=c.toDataURL('image/png')}
}catch(x){r.erros.push(String(x&&x.stack||x))}
fim()})();</script>"""


def navegador():
    if os.environ.get("CHROME"):
        return os.environ["CHROME"]
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge", "microsoft-edge"):
        if shutil.which(n):
            return shutil.which(n)
    fixos = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    for v in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        if os.environ.get(v):
            fixos += [os.environ[v] + r"\Google\Chrome\Application\chrome.exe", os.environ[v] + r"\Microsoft\Edge\Application\msedge.exe"]
    for f in fixos:
        if Path(f).exists():
            return f
    sys.exit("Não achei Chrome, Edge nem Chromium. Informe o caminho na variável CHROME.")


def constante(fonte, nome, padrao):
    m = re.search(rf"\b{nome}\s*=\s*([\d.]+)", fonte)
    return float(m[1]) if m else padrao


def med(v):
    return sorted(v)[len(v) // 2]


def p95(v):
    return sorted(v)[int(len(v) * 0.95)]


def main():
    for saida in (sys.stdout, sys.stderr):  # o terminal do Windows nem sempre usa UTF-8
        if isinstance(saida, io.TextIOWrapper):
            saida.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("arquivo", type=Path)
    ap.add_argument("--dur", type=float)
    ap.add_argument("--fps", type=float)
    ap.add_argument("--query", default="")
    ap.add_argument("--tira", type=Path)
    ap.add_argument("--foto", type=Path, help="salva um quadro em tamanho real")
    ap.add_argument("--em", type=float, default=0.0, help="instante da foto, em segundos")
    ap.add_argument("--ms", type=float, default=30)
    o = ap.parse_args()
    fonte = o.arquivo.read_text("utf-8")
    dur, fps = o.dur or constante(fonte, "DUR", 8.0), o.fps or constante(fonte, "FPS", 30.0)

    i = re.search(r"<head[^>]*>", fonte, re.IGNORECASE)
    pagina = fonte[: i.end()] + ANTES + fonte[i.end():] if i else ANTES + fonte
    prova = DEPOIS.replace("__DUR__", repr(dur)).replace("__FPS__", repr(fps)).replace("__EM__", repr(o.em) if o.foto else "null")
    j = pagina.lower().rfind("</body>")
    pagina = pagina[:j] + prova + pagina[j:] if j >= 0 else pagina + prova
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        p = Path(d) / "prova.html"
        p.write_text(pagina, "utf-8")
        url = p.as_uri() + ("?" + o.query if o.query else "")
        cmd = [
            navegador(), "--headless=new", "--edge-skip-compat-layer-relaunch", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
            f"--user-data-dir={Path(d) / 'perfil'}", "--dump-dom", url,
        ]
        try:
            dom = subprocess.run(cmd, capture_output=True, timeout=240, check=False).stdout.decode("utf-8", "replace")
        except subprocess.TimeoutExpired:
            sys.exit("FALHA  o navegador passou de 240 s: quadro lento demais ou laço infinito")
    m = re.search(r'<pre id="__saida">(.*?)</pre>', dom, re.DOTALL)
    if not m:
        sys.exit("FALHA  a página não respondeu (erro de sintaxe no script?)")
    r = json.loads(html.unescape(m[1]))
    for e in r["erros"]:
        print("ERRO   ", e)
    if "falta" in r or "passo" not in r:
        sys.exit(f"FALHA  {'falta ' + r['falta'] if 'falta' in r else 'a prova parou no meio'}")

    falhas = 0

    def diz(ok, texto, aviso=False):
        nonlocal falhas
        falhas += not ok and not aviso
        print("ok     " if ok else "AVISO  " if aviso else "FALHA  ", texto)

    passo, n = r["passo"], len(r["passo"])
    print(f"{o.arquivo.name}: {r['tela'][0]}x{r['tela'][1]}, {dur:g} s, {n} quadros")
    diz(not r["erros"], "sem erros de JavaScript")
    diz(r["pausa"], "a primeira chamada de desenhar(t) pausa o automático")
    diz(r["deterministico"], "o mesmo t dá sempre a mesma imagem")
    diz(r["fecha"], f"desenhar({dur:g}) é igual a desenhar(0)")
    # t % DUR faz a linha acima passar mesmo com o loop quebrado; a emenda de verdade é esta:
    vizinhos = passo[-6:-1] + passo[:5]
    diz(passo[-1] <= 1.6 * max(vizinhos) + 0.02, f"emenda do loop: muda {passo[-1]:.2f}; vizinhos mudam até {max(vizinhos):.2f}")
    # salto = um passo bem maior que o normal daquele trecho (cerca de 0,8 s em volta)
    saltos = [k for k in range(n - 1) if passo[k] > 2 * med([passo[(k + d) % n] for d in range(-12, 13)]) + 0.05]
    diz(not saltos, "sem saltos entre quadros" if not saltos else "saltos em t = " + ", ".join(f"{k / fps:.2f}" for k in saltos[:8]))
    diz(min(passo) > 0.01, f"nada parado: o quadro que menos muda, muda {min(passo):.2f}")
    # movimento contínuo acumula (2 quadros mudam mais que 1); chuvisco não acumula
    vivas = [razao for muda, razao in r["regioes"] if muda > 0.05] or [0]
    ruins = sum(v < 1.25 for v in vivas) / len(vivas)
    diz(ruins < 0.05, f"sem chuvisco: {ruins:.0%} das regiões tremem sem sair do lugar (2 quadros mudam {med(vivas):.2f}x o que 1 muda; chuvisco fica perto de 1)")
    diz(min(r["aceso"]) > max(0.002, 0.25 * med(r["aceso"])), f"nenhum quadro vazio: de {min(r['aceso']):.1%} a {max(r['aceso']):.1%} da tela acesa")
    diz(p95(r["tempos"]) < o.ms, f"tempo por quadro: mediana {med(r['tempos']):.0f} ms, 95% em até {p95(r['tempos']):.0f} ms (limite {o.ms:g})", aviso=True)
    fora = re.findall(r"""(?:src|href)\s*=\s*["']https?://[^"']+|@import[^;]+|\bfetch\(|\bimport\s*\(""", fonte)
    diz(not fora, "arquivo único, sem nada de fora" if not fora else "depende de algo externo: " + fora[0])
    for nome, destino in (("tira", o.tira), ("foto", o.foto)):
        if destino:
            destino.write_bytes(base64.b64decode(r[nome].split(",", 1)[1]))
            print(f"{nome}    ", destino)
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
