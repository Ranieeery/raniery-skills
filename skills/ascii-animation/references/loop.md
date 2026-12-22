# Fechar o loop

- [A armadilha](#a-armadilha)
- [Receitas](#receitas)
- [Atrasos](#atrasos)
- [Roteiro que desmonta e remonta](#roteiro-que-desmonta-e-remonta)

Use `T = t / DUR`, de 0 a 1. O loop fecha quando toda grandeza vale o mesmo em `T = 0` e `T = 1`, **e** chega lá com a mesma velocidade.

## A armadilha

O controle faz `t % DUR`, então `desenhar(8)` é igual a `desenhar(0)` até num loop quebrado. O que importa é o passo do último quadro para o primeiro ser do tamanho dos passos vizinhos. O verificador mede isso na linha "emenda do loop".

## Receitas

**Oscilar.** `Math.sin(TAU * n * T + fase)` com `n` inteiro. Some duas ondas com `n` diferentes para não parecer pêndulo.

**Pulsar sem simetria** (fecha rápido, abre devagar). Uma fase entortada que continua periódica:
```js
function pulso(p, K){ const g = 0.25 + Math.atan(K * Math.tan(PI * (p - Math.round(p)))) / PI; return 0.5 - 0.5 * Math.cos(TAU * g); }  // K perto de 2
```
`tan` é cara: guarde um período numa tabela.

**Clarão ou onda de luz.** `Math.exp(k * (Math.cos(TAU * (n * T - c)) - 1))`: um pico suave por ciclo no instante `c`; `k` maior, mais curto. Com `c` crescendo ao longo da forma, o brilho viaja por ela.

**Girar um desenho.** Se ele tem simetria de ordem `m`, basta girar `J/m` de volta. Dois braços iguais: meia volta em 8 s, devagar e sem emenda.

**Girar com velocidades diferentes** (dentro mais rápido que fora). Uma textura só se enrola até virar listras e não volta. Duas saídas:
- *Grupos de gêmeas:* cada partícula pertence a um grupo de `N` iguais, igualmente espaçadas na mesma órbita. No loop o grupo anda `J` posições, com `J = Math.round(N * voltas)`: cada uma chega ao lugar de outra. Se elas piscam, a fase muda de gêmea para gêmea (`TAU * Q * i / N`) e a frequência é um inteiro mais `Q * J / N`.
- *Cena inteira com simetria:* para girar um objeto cheio de enfeites, construa um quarto dele, repita 4 vezes e gire um quarto de volta. Galhos, bolas e luzes chegam ao lugar dos gêmeos. Luz que pisca `n + k/4` vezes, com a fase adiantada `k/4` em cada quarto, também chega ao mesmo brilho, e os quartos não piscam juntos.
- *Anéis misturados:* divida o raio em uns 9 anéis. O anel `k` tem textura com simetria `m` e gira `J/m` de volta, mais rápido por dentro. Em cada ponto, misture os dois anéis vizinhos com peso suave.

**Correr sem fim** (plâncton, neve, estrelas próximas). Filas de `M` pontos iguais, espaçados de `PER / M`. No loop cada um anda um espaço e ocupa o lugar do seguinte. Se os iguais também giram (asteroides), o de número `i` gira `K * (i + T) / M` de volta, com `K` inteiro: ao chegar ao lugar do seguinte, chega à rotação dele. O desvio lateral depende da **posição** (`sin(n * TAU * y / PER)`), não do tempo. `PER` é maior que a tela, para a volta acontecer fora dela. Coisas pequenas devem andar menos de meia célula por quadro; mais rápido que isso, parecem piscar em vez de se mover.

**Ruído que anda.** Ruído com período inteiro `P` no eixo do movimento (`ruido(x, y, P, k)` na base repete em `x`), deslocado de um múltiplo de `P` por loop. Camadas com múltiplos diferentes escondem a repetição.

**Nascer e sumir** (pétala, faísca, poeira). Cada partícula tem vida `l = frac(T + f)`, com `f` espalhado entre 0 e 1, e opacidade zero nas duas pontas, como `sin(PI * l) ** 2`. Sempre há umas nascendo e outras sumindo.

**Pares simétricos.** Se o desenho dá meia volta, enfeites vêm em pares a 180 graus. Os dois do par podem ter fases diferentes se piscarem em ciclos meio-inteiros (0,5; 1,5): no fim, cada um está no lugar e no brilho do outro.

**Mudar de cor.** Paleta circular em tabela (`cor(u)` com `u` de 0 a 1 e a última cor igual à primeira) e `u = T - atraso`. Entre cores opostas, desvie do cinza.

## Atrasos

Para uma parte seguir outra, avalie a mesma função em um tempo anterior: `td = t - s * 1.2`, com `s` de 0 (base) a 1 (ponta). Como tudo é periódico, isso não quebra o loop e já cria a onda que desce pelo tentáculo. As funções precisam aceitar `t` negativo: use `x - Math.floor(x)` em vez de `%`.

## Roteiro que desmonta e remonta

A imagem do fim precisa ser a do começo, no mesmo movimento. Trate como **duas cópias da mesma cena**: a velha, que se desfaz, e a nova, que nasce. O movimento contínuo delas difere de exatamente um loop: a velha gira com `V * t`, a nova com `V * (t - DUR)`. Em `t = DUR` a nova está onde a velha estava em `t = 0`.

- Cada ponto tem uma casa e um lugar flutuando. Um peso de 0 a 1, com easing, diz quanto ele está em cada um. Saída e volta usam tempos próprios, com um pequeno sorteio, para virar onda e não bloco.
- `x*x*x*(x*(6*x - 15) + 10)` sai e chega parado: serve para viajar.
- `1 + 2.2*(x-1)**3 + 1.2*(x-1)**2` passa um pouco e volta: serve para aparecer com graça.
- Queda com quiques: parábolas em sequência, cada uma mais baixa e curta, com um leve amassado no toque.
- Clarão de evento sobe em cerca de 0,1 s e desce em exponencial. Subir em um quadro só parece defeito.
- Movimentos de fundo (neve, estrelas, balanço) ignoram o roteiro e fecham sozinhos.
