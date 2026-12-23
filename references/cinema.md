# Acabamento cinema (padrão para vídeo novo)

Nasceu em 22/12/2026, depois da crítica "a capa não ficou legal e o vídeo está bem cru". 

## O que separa o cru do profissional
| Cru | Cinema |
|---|---|
| Texto solto em fundo vazio | Um mundo só (lua, névoa, poeira) do primeiro ao último quadro |
| Tudo no mesmo plano | 3 a 5 camadas: fundo, número, personagem **na frente do número**, estojo, poeira desfocada |
| Texto que aparece | Letra que sobe de uma máscara, com desaceleração forte |
| Corte seco sem peso | Câmera avança e desfoca no corte, treme no golpe e assenta em ~10 quadros |
| Movimento nítido demais | Borrão na direção e na medida da velocidade |
| Fonte de sistema | Bebas Neue para número e golpe; Montserrat para o apoio |
| Várias cores | Fundo na cor da carta + dourado **só no dinheiro** + vermelho **só nos olhos** |
| Tela parada depois que o texto entra | Algo relevante muda a cada 1,5 s no máximo (o `conferir.py` mede) |
| Batida e toques | Trilha estéreo; a música some 5 quadros antes da virada e volta num golpe grave |
| Capa = quadro do vídeo | Capa própria: personagem grande + estojo + preço |

## Passo a passo
1. **Fato com fonte.** Sem número confirmado não há gancho.
2. **Personagem recortado da própria carta:** `python -I scripts/recorte.py cartas/x.png nome --janela x0,y0,x1,y1 --hsv 118-165,45,55 --olhos "x,y;x,y"`. `--janela` é a moldura da arte; `--hsv` é a cor do personagem (matiz do OpenCV, 0 a 179); `--fora` e `--apagar` limpam sobras. **Olhe os três PNGs em tamanho real.** A versão `_sombra` (preta, só contorno aceso) aguenta ampliação de 4 a 5 vezes; a `_cor` fica mole, então use pouco. Personagem da mesma cor do fundo recorta mal: nesse caso o herói é o estojo.
3. **Estojo e fundo em camadas:** `scripts/estojo.py ... --camada estojo --angulos " -22,0,22" --escala 130` e `--camada fundo` (uns 30 s no total). Apare os PNGs na borda. O nome do arquivo não pode ter espaço.
4. **Tomadas 3D** `giro` e `olhos` (uns 4 s por quadro, em segundo plano).
5. **Roteiro** a partir de `dados/modelos/cinema.json`.
6. **Prove antes de renderizar:** `python -I scripts/cinema.py <slug> --quadros --escala 0.5 capa 0 24 145 256 372`. Miniatura esconde defeito: abra grande.
7. **Render:** `python -I scripts/cinema.py <slug>` (uns 5 a 6 min: vídeo, capa, legenda e story), depois `python -I scripts/conferir.py <slug>`. Olhe tiras de 3 em 3 quadros em volta de cada corte.

## Cenas
| Tipo | Mínimo | Campos | O que faz |
|---|---|---|---|
| `gancho` | 45 | `sobre`, `texto` | Número gigante atrás do personagem; estojo entra voando; clarão no quadro 22 |
| `estojo` | 45 | `video`, `de`, `sobre`, `texto`, `nota`, `marca` [x, y, raio] | Giro 3D com anel desenhado em volta da nota |
| `quantos` | 60 | `n` (até 12), `sobre`, `texto` | Estojos caem um a um, com contador e nota musical por carta |
| `subida` | 95 | `a` {titulo, valor, n}, `b` {titulo, n}, `vezes` | Carta barata, câmera sobe na coluna de luz, valor conta até o alto |
| `olhos` | 75 | `video`, `sobre`, `virada`, `pulo` [x, y, altura] | Entra na arte, silêncio, personagem salta da carta. `pulo` é onde ele está no último quadro do clipe |
| `escolha` | 60 | `texto`, `opcoes` [2], `pede` | Pergunta com dois botões que pulsam |
| `marca` | 30 | `texto`, `sub` | Logo com brilho passando |

| `evolucao` | 180 | `fases` [3 × {img, nome, peso}], `marcos` [2ª fase, troca], `troca` | Três formas com nome e peso; a troca gira e vira a última. `img: "heroi"` usa o recorte |
| `sombra` | 120 | `vira`, `virada` | Sombra de pessoa na parede que vira o personagem |
| `frio` | 110 | `sobre`, `a.n`, `b.n`, `vira` | Temperatura cai, gelo fecha a borda, olhos abrem no escuro |
| `plateia` | 80 | `vira` | Fila de pessoas; os olhos acendem um a um |

`gancho` aceita `semEstojo` e `claro` (título branco, quando não se fala de dinheiro); `capa` aceita os mesmos campos.
**Legenda da fala** (`fala` em qualquer cena): `|` separa blocos de 1 a 3 palavras, `*BLOCO*` cresce, `~bloco` ocupa o tempo sem aparecer (o título já diz), `falaDe` é o quadro em que começa. Sem voz, o tempo é proporcional às letras.

**Com narração** (`"voz": "videos/<slug>/voz.mp3"`, relativo a `public/`): o texto de todas as `fala`, em ordem, tem de ser o texto narrado. O motor transcreve, casa palavra por palavra e define `dur`, `vira` e `marcos`; os valores do JSON deixam de valer.
- `@bloco` marca a virada da cena (na `evolucao`, dois `@` = os dois `marcos`); combina com `~` e `*`: `@~não é ela`, `@*BLOCO*`.
- O que o título já mostra entra como `~bloco`: sem ele a fala não casa.
- Rode primeiro `cinema.py <slug> --som` e leia "voz: X/Y palavras casadas". Abaixo de 80% ele aborta. Nome próprio não casado (Gastly) é normal: confira a pronúncia de ouvido.
- Música e efeitos caem 12 dB durante a fala. `storyAte` conta quadros já com a duração da voz: confira o story, porque a cena que não cabe é pulada.
- Prefira a tomada sem pausa no meio da frase: a primeira do Gengar parava em "já foi... humano".

**Corrigir só uma cena:** `cinema.py <slug> --so-video --refazer 1,6` renderiza as cenas 1 e 6 (contando de 0) e troca no vídeo pronto. Só vale se as durações não mudaram.
`capa.arquivo` usa uma capa pronta (série com capa própria) no lugar da capa do motor.

**Story:** `storyAte` (padrão 210) é o limite de quadros tirados do vídeo.

Comece cada cena em múltiplo de 15 quadros. Não use as sete sempre: troque a ordem e o herói para os vídeos não ficarem iguais.

## Capa
Um personagem, uma carta, um preço. Tudo que importa entre y 240 e 1680, porque a grade do Instagram corta em 3:4. Teste reduzida a 250 px de largura: se o preço não ler, está errada. Sem adesivo vermelho e sem texto miúdo da carta atrás do título.

## Limites
- Trilha sintetizada é boa para efeito e tensão, não substitui música produzida.
- A etiqueta do estojo é genérica: não imite a de empresas de avaliação.
- Se a imagem não for a da versão exata que foi vendida, diga na legenda.
- Bom acabamento não garante alcance.
