---
name: ascii-animation
description: Creates and fixes ASCII art animations in a single HTML canvas file, seamlessly looping, with light, color and volume made only of text characters. Use for animated ASCII scenes, themes, backgrounds, social posts or greeting cards, or when one of these animations jumps at the loop, flickers or runs slowly. Not for static terminal banners or text diagrams.
metadata:
  version: "1.1.0"
---

# Animação em ASCII

O resultado é **um arquivo HTML** que abre sozinho no navegador e mostra uma cena viva, em loop sem emenda visível, desenhada só com letras. Bem feito, parece um render 3D que por acaso é feito de caracteres. Mal feito, parece uma chuva de letras piscando.

A diferença vem de uma ideia só: **calcule luz, não letras**. A cena é uma soma contínua de luz por célula, com posições em sub-célula. A letra é escolhida no último passo, pela quantidade de luz. Quem escolhe a letra cedo demais, ou move coisas de célula em célula, ganha degraus e chuvisco.

## Passo a passo

1. **Feche a cena.** Leia [references/cena.md](references/cena.md) e transforme o pedido em decisões: o que faz o assunto ser reconhecido, que movimentos existem, de onde vem a luz, paleta e enquadramento. Se o pedido for curto ("faz um vulcão"), decida você e conte as escolhas em poucas linhas; não devolva um questionário.

2. **Planeje o loop antes de escrever código.** Liste cada movimento e como ele volta ao começo. Se algo gira com velocidades diferentes, cai, nasce ou sobe, leia [references/loop.md](references/loop.md): loop remendado no fim quase sempre exige refazer a cena.

3. **Copie [assets/base.html](assets/base.html)** com o nome da cena e troque só o bloco CENA (e o FORMATO, se preciso). A base já traz o motor pronto: máscaras das letras, soma de luz em sub-célula, bloom, conversão em letras e controle. Não reescreva o motor: ele guarda correções sutis, como a letra que se dissolve na seguinte perto do limiar. Para esferas, bichos, rochas, objetos e figuras pequenas, cole de [assets/pecas.js](assets/pecas.js) as peças que for usar, em vez de reescrevê-las.

4. **Modele a cena.** Consulte em [references/formas.md](references/formas.md) a técnica do tipo de assunto: disco, corpo translúcido, tentáculo, pétala, sólido, partículas, texto. Faça primeiro o protagonista parado e bonito, depois o movimento, depois o fundo.

5. **Verifique com o script** (precisa de Python 3.10+ e Chrome, Edge ou Chromium):

   ```bash
   python scripts/verificar.py cena.html --tira tira.png --foto foto.png --em 1.3
   ```

   Ele desenha todos os quadros e acusa emenda ruim, saltos, chuvisco, quadro vazio, lentidão e falta de determinismo. Sem navegador disponível, diga que a verificação não foi feita.

6. **Olhe a tira e a foto.** A tira mostra 8 momentos do loop; a foto, o instante `--em` em tamanho real, onde aparecem rosto ilegível e luz estourada que a tira esconde. Abra as duas e julgue. Os números não dizem se a rosa parece uma rosa. Pergunte: reconheço o assunto em um segundo? Há contraste entre claro e escuro dentro do protagonista? Qualquer quadro serviria de capa? O fundo compete com ele? Procure o sintoma em [references/ajustes.md](references/ajustes.md), corrija e rode de novo; espere duas ou três voltas.

## O contrato da cena

- `window.desenhar(t)` desenha o instante `t`, em segundos, e a primeira chamada pausa a animação automática. É isso que permite gravar vídeo quadro a quadro e verificar.
- **Tudo é função de `t`.** Nada de `Math.random()` ou relógio dentro do quadro, nem estado vindo do quadro anterior. Sorteie posições uma vez, ao abrir, com `rnd()`, que tem semente fixa.
- **Mire em menos de 30 ms por quadro.** O que não muda com o tempo vira tabela na abertura.
- **Um arquivo só**, sem fontes nem bibliotecas de fora. Fundo `#000`. Sem marca d'água nem contador, a não ser que peçam.
- Deixe no topo, em variáveis com nome claro, o que a pessoa vai querer trocar: centro, escala, um nome.

## Formatos

| Uso | Tela | Célula | Corpo | Duração |
|---|---|---|---|---|
| Post 4:5 (padrão) | 1080x1350 | 11x13 | 14 | 8 s |
| Vertical 9:16 | 1080x1920 | 9x10 | 12 | 8 s; 16 s se houver roteiro |
| Quadrado | 1080x1080 | 11x13 | 14 | 8 s |

Células menores dão mais detalhe e custam mais tempo. Texto legível e rostos pedem a célula menor (9x10), também no 4:5: um olho precisa de umas 5 células de largura para ler como olho.

## Como o motor converte luz em letra

- A cena soma luz em `dR, dG, dB` (corpos, com a rampa ` .:-=+*#%@`) e em `sR, sG, sB` (pontos de luz, só com `.`, `+` e `*`).
- `deposita(...)` divide a luz de um ponto entre as 4 células vizinhas. É o que faz algo andar meio pixel sem saltar.
- A curva `1 - exp(-1.25 * luz)` comprime os claros: somar mais luz nunca estoura de repente. Trabalhe entre 0,05 e 2.
- A cor sai da proporção entre os três canais e o brilho, da soma. Para escurecer, reduza os três juntos; para mudar o tom, mude a proporção.
- `bR, bG, bB` alimentam o bloom. Mande só as partes claras, com `suave(...)`; bloom em tudo vira névoa.

## Ao entregar

Diga onde está o arquivo, o que o verificador confirmou e o que não foi conferido, e quais números do topo mudam o enquadramento. Mostre a tira se puder.
