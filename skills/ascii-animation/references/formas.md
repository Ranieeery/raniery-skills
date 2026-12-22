# Modelar em luz

- [Dois jeitos de desenhar](#dois-jeitos-de-desenhar)
- [Disco inclinado](#disco-inclinado-galáxia-anéis-acreção)
- [Corpo translúcido](#corpo-translúcido-água-viva-bolha-fantasma)
- [Fios e tentáculos](#fios-e-tentáculos)
- [Camadas opacas](#camadas-opacas-flor-folha-fita)
- [Nuvem de pontos em 3D](#nuvem-de-pontos-em-3d-árvore-pelo-explosão)
- [Sólidos e texto](#sólidos-e-texto-sobre-a-cena)
- [Bicho e rosto](#bicho-e-rosto)
- [Rocha](#rocha)
- [Vidro e objeto torneado](#vidro-e-objeto-torneado)
- [Sombra de uma peça na outra](#sombra-de-uma-peça-na-outra)
- [Figura pequena ao longe](#figura-pequena-ao-longe)
- [Fundo](#fundo)
- [Quando fica lento](#quando-fica-lento)

## Dois jeitos de desenhar

As funções citadas entre parênteses estão prontas em [../assets/pecas.js](../assets/pecas.js).

**Por célula:** para cada célula, descubra que ponto da superfície aparece ali. Serve para discos, esferas, pétalas e fluidos. Use 9 amostras por célula (3x3): com uma só, as bordas ficam serrilhadas e tremem.

**Por ponto:** espalhe milhares de pontos sobre a forma, projete e use `deposita`. Serve para estrelas, fios, galhos e corpos translúcidos. Multiplique a luz de cada ponto pela área ou comprimento que ele representa, dividido por `CW * CH`. Assim o brilho não depende de quantos pontos você usou nem da escala.

## Disco inclinado (galáxia, anéis, acreção)

- Da tela para o disco: desfaça a rotação, divida o eixo curto pelo cosseno da inclinação e leia raio e ângulo.
- Guarde o desenho numa tabela em coordenadas polares (raio x ângulo) e leia com interpolação. Só os ângulos mudam por quadro.
- Braço de espiral: distância angular até uma espiral logarítmica, com gaussiana, multiplicada por ruído em três tamanhos. O ruído também empurra a borda, senão vira linha.
- Poeira é **multiplicação**: escurece o que está atrás. Deixe um pouco de marrom, para não parecer buraco.
- Perto do centro dê espessura: sorteie altura para as estrelas ou some elipsoides com gaussiana.
- Lado que se aproxima mais claro e branco, lado que se afasta mais escuro e vermelho: o disco ganha direção.
- Luz curvada por gravidade: calcule as trajetórias uma vez, ao abrir, numa tabela por distância ao centro. No quadro, cada raio só consulta onde cruza o disco, na primeira e na segunda passagem. O arco por cima aparece sozinho e se move junto, algo difícil de imitar pintando à mão.

## Corpo translúcido (água-viva, bolha, fantasma)

- Percorra a superfície inteira, frente e trás, somando luz sem esconder nada. O contorno fica mais claro sozinho, porque ali a superfície está de lado e acumula mais pontos.
- Parede de trás com cerca de 75% da luz da frente. Uma segunda parede interna, menor e fraca, dá espessura.
- Gomos: `cos(n * ângulo)` elevado ao cubo como faixas claras. Franja: ondas que crescem só perto da borda.
- O miolo encobre em parte o que está atrás: multiplique a luz existente por uns 0,4 e some a dele.

## Fios e tentáculos

- Calcule a curva em uns 150 pontos, com `s` de 0 na raiz a 1 na ponta. O balanço cresce com `s`, com atraso no tempo e fase própria.
- Troque a rampa por traços (`| / \ ( )`) que acompanham a curva. Some por célula a direção em **ângulo dobrado** (`cos 2a`, `sin 2a`), porque subir e descer são a mesma direção. No fim, misture as máscaras dos traços com pesos suaves: escolher uma só faz a letra pular.
- `themes/agua-viva.html`, no repositório da skill, tem essa parte completa.

## Camadas opacas (flor, folha, fita)

- Pinte numa malha 3x mais fina que as letras, de trás para a frente, misturando com a opacidade da borda. No fim, cada célula tira a média dos seus 9 pontos.
- Cada forma precisa da **distância até a sua borda** `d`. Dela saem quatro coisas: opacidade (`d / fio + 0.5`, entre 0 e 1), realce fino na borda, corpo que clareia do fundo para fora e a sombra que a forma de cima joga na de baixo.
- Essa sombra é o que separa pétalas da mesma cor. Ela depende da distância até a borda da pétala de cima e some suavemente.
- Rosa: umas 11 pétalas, com raio crescente e giro de 2,4 rad entre uma e a próxima (ângulo áureo), da frente para trás. O miolo se desloca para onde a flor olha, e as de fora se movem mais.
- Metal ou cetim: contraste alto, com faixas claras estreitas sobre meio-tom escuro. Uma curva como `e*e / (0.4 + e)` ajuda.

## Nuvem de pontos em 3D (árvore, pelo, explosão)

- Guarde cada ponto em coordenadas da peça (quanto do galho, abertura, altura) e não em x, y, z: abrir, girar e balançar viram contas curtas.
- Profundidade em conta simples: some `z * 0.17` ao y e escureça o que está atrás.
- Luz com a posição: pontas claras e interior escuro, com potência alta (`s ** 1.9`).
- Uns 20 mil pontos cabem no tempo do quadro, com vetores `Float32Array`.

## Sólidos e texto sobre a cena

- Bolas, presentes e letras grossas precisam **tapar** o que está atrás. Some-os numa camada separada com cor e cobertura. No fim, `cena = cena * (1 - cobertura) + sólido`.
- Texto: escreva numa tela à parte com fonte grossa do sistema, leia os pixels e cubra a letra de pontos a cada meia célula. Meça a largura e reduza o corpo se o nome for comprido. Altura de letra abaixo de umas 12 células fica ilegível.
- Bola: normal da esfera, luz difusa e um ponto de reflexo.

## Bicho e rosto

- Corpo: uma espinha em função de `s` (0 no pescoço, 1 na cauda) com raio variável, coberta de esferas próximas numa malha com profundidade (`bola`, `assentaMalha`). Umas 70 esferas bastam, e membros são cadeias curtas do mesmo tipo.
- A onda do nado ou do andar é uma função só, avaliada com atraso ao longo de `s`, com amplitude que cresce para a cauda. A cabeça gira um pouco para o lado contrário.
- Vire o bicho para quem olha: olhos acima, boca abaixo. Um rosto de frente se reconhece muito antes de um perfil ou de uma vista de cima.
- Cabeça em camada separada, por cima. A superfície é uma elipse achatada; a boca é uma faixa escura em curva com um lábio claro embaixo; o olho é um disco quase preto, um aro claro e um ponto de reflexo.
- Brânquias, penas e pelos: um cabo curvo com fios dos dois lados, mais claros nas pontas, somados como pontos.

## Rocha

- Uma dúzia de esferas em volta de uma central. Misture a normal da esfera com a direção a partir do centro da rocha, para fundir os volumes.
- Desfaça a rotação em cada ponto antes de ler textura e crateras, senão a superfície escorrega em vez de girar.
- Cratera: perto da borda dela, incline a normal para dentro. Só vale a pena em rochas de mais de uns 10 caracteres.

## Vidro e objeto torneado

- Globo de vidro, de trás para a frente: disco que escurece o fundo, conteúdo, e por último só soma de luz: aro (distância ao centro com potência 16), um arco de janela no alto e um reflexo da base do outro lado. Nada disso muda com o tempo: calcule uma vez.
- Objeto torneado (base, vaso, vela): o raio é função da altura. Desloque a altura por `sqrt(1 - (x/raio)^2)`, para as faixas curvarem e mostrarem volume.

## Sombra de uma peça na outra

É o que mais convence, e custa pouco quando as formas são simples: do ponto, siga na direção da luz e veja se cruza a outra peça. Anel sobre planeta: ache onde o raio corta o plano do anel e use a opacidade dele ali. Planeta sobre anel: o ponto está do lado oposto à luz e a menos de um raio da reta que passa pelo centro. No chão, uma elipse escura sob o objeto já basta.

## Figura pequena ao longe

Desenhe com canvas 2D uma vez, ao abrir, e transforme em pontos (`figura`, `solido`). As partes que se mexem, como pernas, saem ao vivo em poucos pontos. Com menos de uns 25 caracteres de largura, exagere chapéu, chifres e contorno.

## Fundo

- Estrelas em 2 ou 3 profundidades: as próximas são mais claras e se deslocam mais com a câmera. Sorteie o brilho com potência alta: muitas fracas, poucas fortes.
- Brilho colorido atrás do assunto: some direto em `quinas`, bem fraco, e chegue a zero antes da borda da tela. Se cortar na borda, aparece um retângulo.
- Apague as estrelas atrás de corpos opacos.

## Quando fica lento

1. Tabelas para o que se repete: `exp`, `sin`, texturas, contornos, tudo que só depende do raio.
2. Calcule a caixa que envolve cada peça e percorra só ela.
3. Pule cedo: ponto fora da peça, atrás de corpo opaco, luz perto de zero.
4. Isole o laço mais pesado numa função curta, só com números e vetores tipados, sem criar objetos.
5. Só então reduza amostras. Trocar 9 por 4 nas partes de fundo quase não aparece.

A base desenha alguns quadros ao abrir para o navegador otimizar o código antes de a animação começar.
