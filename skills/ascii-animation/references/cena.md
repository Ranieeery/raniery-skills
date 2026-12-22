# Fechar a cena

Um pedido como "uma água-viva em ASCII" deixa quase tudo em aberto. As decisões abaixo separam uma cena marcante de uma genérica. Tome-as antes do código.

## 1. O traço que faz reconhecer

Pergunte o que alguém citaria ao descrever o assunto de memória, e gaste ali a maior parte do esforço:

| Assunto | O que faz reconhecer | O erro comum |
|---|---|---|
| Buraco negro | O arco de luz por cima da sombra, da parte de trás do disco | Um anel com uma bola preta no meio |
| Rosa | Borda clara da pétala contra a sombra funda onde uma entra sob a outra | Bola vermelha chapada |
| Água-viva | Ver os tentáculos de trás através do sino | Cogumelo opaco |
| Galáxia | Braços como nuvens, com poeira escura no lado de dentro | Linhas em espiral |
| Pinheiro | Pontas claras e miolo escuro, em camadas | Triângulo verde |

Quase sempre o traço é uma **relação entre claro e escuro**, não um contorno. Em ASCII isso pesa mais, porque a letra é a luz.

## 2. As partes

Descreva o protagonista em 3 a 6 partes, com quantidade e posição ("nove rosas: sete vermelhas, duas claras; as do meio de frente, as da borda viradas para fora"). Números evitam que tudo saia igual. Depois dê a cada parte uma **variação interna**: nada tem cor ou brilho chapado.

## 3. Movimento em camadas

Uma cena hipnotiza quando há de três a cinco movimentos com ritmos diferentes:

- **Principal:** define o assunto (girar, pulsar, respirar).
- **Consequência:** outra parte responde com atraso (tentáculos atrás do sino, folhas atrás do galho). O atraso dá peso e vida.
- **Luz:** uma onda de brilho ou cor que percorre a forma.
- **Câmera:** o conjunto balança poucos graus ou poucos pixels.
- **Ambiente:** poeira, plâncton, neve, estrelas piscando.

Regras que valem para todos: acelerar e frear suavemente; gêmeos nunca em sincronia (cada tentáculo, luz ou pétala com fase própria); nada parado; nada mais rápido que o principal, a não ser um evento de roteiro. Fuja da simetria no tempo: um pulso real contrai rápido e relaxa devagar.

## 4. Luz e cor

- Decida **uma origem para a luz** (do alto à esquerda, do próprio corpo, do núcleo) e respeite em todas as partes.
- Monte a paleta por função, do escuro ao claro: sombra, meio-tom, realce. A sombra tem cor (vinho, azul-marinho, marrom), não é cinza.
- Duas ou três famílias de cor bastam. Uma cor de destaque em pouca área (o dourado da fita, o rosa da nebulosa) vale mais que cinco espalhadas.
- O ponto mais claro puxa um pouco para o branco e recebe o bloom.

## 5. Enquadramento

- O protagonista ocupa de 55% a 92% da largura: menos se tem partes compridas, mais se é um disco. Assunto alto e estreito (vela, torre, garrafa) se mede pela altura: de 60% a 75% da tela, engordando um pouco as proporções reais.
- O centro dele fica um pouco acima do meio da tela. Em 1080x1350, entre y = 400 (se algo pende para baixo) e y = 600.
- Deixe respiro embaixo: o conteúdo importante termina perto de y = 1150.
- O fundo vai até as bordas e **não disputa**: estrelas, partículas ou versões pequenas e apagadas do tema, em duas ou três profundidades, com cerca de um terço do brilho.
- Exponha centro e escala no topo do arquivo e na URL (`?cx=540&cy=600&s=1`). A base já faz isso; use `CX`, `CY` e `S` em toda a cena.

## 6. Cena viva ou roteiro

**Cena viva** é o padrão: já começa pronta, sem nascer do nada, e qualquer quadro serve de capa.

**Roteiro** é para quando há uma história ou mensagem (um cartão com nome). Comece com a imagem pronta por cerca de 1 s, porque a primeira imagem é a capa; desmonte, remonte por etapas e termine onde começou. Dê a cada etapa um tempo com nome no código (`T_LUZ = 8.3`), sobreponha um pouco as etapas e use 16 s. Receita em [loop.md](loop.md#roteiro-que-desmonta-e-remonta).
