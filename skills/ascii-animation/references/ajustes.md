# Ajustar pelo que se vê

A primeira versão quase nunca acerta a luz. Olhe a tira e uma foto em tamanho real (`--foto`), ache o sintoma aqui e mude uma coisa de cada vez.

## Luz e leitura

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| Protagonista chapado, quase tudo `%` e `@` | Luz demais; pontos claros somados no miolo | Corte a luz pela metade e escureça o interior antes de mexer na cor |
| Rosto ou detalhe some na metade de baixo | Luz muito de cima ou de lado | Traga a luz para a frente (`z` perto de 0,8), some um pouco de luz ambiente e achate a normal do rosto |
| Boca, olho ou logotipo ilegível | Detalhe menor que uma célula | Célula 9x10, traço de pelo menos uma célula, detalhe maior que o natural e uma faixa clara ao lado do escuro |
| Metade do objeto vira preto | Sombra sem piso | Ponha um mínimo na luz difusa, cerca de 0,16 |
| Corpo parece um cacho de bolhas | Cada esfera com a sua própria normal | Aproxime as esferas e misture a normal de cada uma com a do corpo inteiro (cerca de 40% e 60%) |
| Rocha ou pele fragmentada | Textura com contraste demais | A textura varia de 0,6 a 1,3 em torno da luz, não de 0,3 a 1,5 |
| Mancha clara no lado de dentro de uma curva | Pontos se amontoam onde a fita dobra | Multiplique pela área real: `1 + lado * distância * curvatura` |
| Cor do fundo aparece por cima do corpo | Cobertura baixa | Aumente a cobertura separada da luz, por exemplo `min(1, opacidade * 1.5)` |
| Fundo disputa atenção | Brilho parecido com o do protagonista | Reduza para um terço; massas grandes de cor mais ainda |
| Peça se confunde com a vizinha | Mesmo tom, bordas encostadas | Mude de lugar para um trecho escuro; é mais eficaz que mudar a cor |

## Composição

- Vazio grande embaixo: aumente e desça o protagonista antes de inventar mais enfeite.
- Peças de segundo plano na frente de partes importantes: afaste ou dê uma camada própria, mais à frente.
- Um segredo na cena (alguém passando ao longe) funciona com pouca luz e um momento de contraste, como cruzar a lua. Mostre pela silhueta: nesse tamanho, detalhe não aparece.

## O que o verificador acusa

| Aviso | Causa comum |
|---|---|
| O mesmo t dá imagens diferentes | `Math.random()` no quadro ou camada que não foi zerada por inteiro |
| Emenda do loop | Ciclo não inteiro ou textura que não repete no deslocamento |
| Salto | Troca de camada, `if` sem transição, evento que sobe em um quadro só |
| Chuvisco | Pontos pequenos rápidos demais; ponha mais iguais na fila, cada um andando menos |
| Lento | Veja [formas.md](formas.md#quando-fica-lento) |

Teste também com metade da escala (`--query "s=0.5"`): denuncia posição ou tamanho que não acompanha `S`.
