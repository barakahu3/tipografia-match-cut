# Tipografia com corte casado (motor Remotion)

Palavra parada com objetos trocando, texto cinético, duelo, ranking, manifesto. Para explicação, notícia, carta ou preço, use `cinema.md`.

**A ideia da tipografia:** palavra e forma escura travadas no mesmo lugar, mundo trocando em volta. Se a palavra ou a forma se mexer no corte, o efeito morre.

## 1. Quando usar
- **Bom para:** tese em 20 a 60 palavras, abertura de série, teaser, manifesto, votação, top 3.
- **Ruim para:** explicação com muitos dados, diálogo, tutorial.
- **Duração:** 12 a 20 s.

## 2. Receita
| Bloco | Tempo | Cena no JSON | Regra |
|---|---|---|---|
| Gancho | 0–1,5 s | `objetos` com círculo | Palavra já no quadro 0. Um objeto a cada 5 quadros |
| Rajada | 1,5 s | `rajada` | A palavra central em 12 a 18 materiais, 2 a 4 quadros cada |
| Pausa | 1,5 s | `limpo` | A frase que passou em pedaços aparece inteira, com risco |
| Lista | 2–4 s | `objetos` com retângulo | Uma palavra por cena, 1 a 3 objetos por palavra, 7 a 15 quadros cada |
| Exagero | 2 s | `mosaico` | As imagens já vistas viram parede e o som cresce |
| Virada | 2 s | `limpo` + `silencio` | Tela lisa e som zero por ~0,5 s. Depois, a frase que muda o sentido |
| Pergunta | 2–2,5 s | `objetos` | Volta um objeto da lista. Palavra-chave em `serifada` |
| Final | 2,5 s | `final` | Logo + o que comentar |

**Texto:** minúsculas, 1 a 4 palavras por linha, ponto final só na palavra de impacto. A ênfase vem de `italico`, tamanho e uma única `serifada`. Uma cor de acento, só em risco ou anel.
**Ritmo:** alterne rápido e parado. Duas rajadas seguidas se anulam.
**Grade:** a 120 BPM, uma batida = 15 quadros. Faça a soma dos `q` de cada cena dar múltiplo de 15; o script avisa quando não dá.
**Clarões:** ordene os materiais do claro ao escuro e de volta. Alternar claro/escuro a cada troca pisca demais e faz mal a quem tem fotossensibilidade.

## 2b. Regras de roteiro
- A primeira frase traz um fato com número, valor ou data. Guarde a fonte em `post.creditos` e nunca invente número.
- O quadro 0 precisa funcionar para quem nunca viu o perfil.
- Um bloco de texto por vez.
- Rajada e frase completa antes dos 5 s; mosaico e silêncio renovam a atenção no meio.
- Termine com uma pergunta fácil em palavras comuns e o pedido de seguir.
- Capa com até 6 palavras, entre y 240 e 1680.
- **Marca:** crie um perfil em `dados/perfis.json` (`nome`, `logo`, `acento`, `seguir`, `hashtags`), ponha a logo em `public/marca/` e use `"perfil": "<nome>"`.

## 2c. Modelos de roteiro prontos (comece por um deles)
Ficam em `dados/modelos/`. Copie para `dados/<slug>.json` e troque tudo que está entre `<<` e `>>`; o `gerar.py` recusa o arquivo enquanto sobrar algum.

| Modelo | Para quê | Exemplo pronto |
|---|---|---|
| `valor-absurdo` | Venda recorde, preço, raridade | `dados/exemplo-colecao.json` |
| `antes-depois` | Mesma coisa em duas épocas, com cartas reais | – |
| `duelo` | A ou B: a votação é o comentário, tema `noite` | – |
| `lancamento` | Coleção nova, data, produto | – |
| `manifesto` | Tese de série ou abertura de tema, sem cartas | – |

## 2d. Formas de edição (varie entre um vídeo e outro)
O corte casado é uma delas. Escolha **uma forma principal** por vídeo e no máximo duas de apoio.

| Cena (`tipo`) | O que faz | Boa para |
|---|---|---|
| `objetos` / `rajada` | Corte casado: texto parado, mundo trocando | Gancho, palavra-chave |
| `cinetica` | Uma palavra enorme por vez, cada uma com um movimento | Gancho sem imagem, tese |
| `pilha` | Cartas caem uma sobre a outra; a última para reta no centro | "olha quantas", coleção |
| `esteira` | A câmera corre de uma carta a outra e para em cada uma | Comparar 2 a 4 cartas, linha do tempo |
| `dividida` | Tela em diagonal, A contra B, com selo no meio | Votação, rivalidade |
| `mergulho` | Mostra a carta e entra num detalhe | Curiosidade da arte, "repara nisso" |
| `ranking` | Número gigante + carta, em contagem regressiva | Top 3, mais caras |
| `cartas`, `mosaico`, `limpo`, `final` | Carta parada, parede, frase, encerramento | Prova, exagero, virada, pergunta |

- **Transições** (`"entra"` na cena que chega): `corte`, `empurra`, `sobe`, `zoom`, `varre`, `iris`, `gira`. Use uma principal e uma de destaque; o script avisa acima de três. Dentro do corte casado, sempre `corte`.
- **Câmera** (`"camera"`): `fixa`, `aproxima`, `afasta`, `mao` (tremido leve), `soco` (tranco na batida). Não use nas cenas de corte casado com vários objetos: a forma escura precisa ficar parada.
- **Temas** (`"tema"` no topo): `papel` (claro, o original), `noite` (escuro com brilho na cor da marca), `retro` (sépia com linhas de TV), `revista` (preto e branco com retícula). O filtro nunca muda a cor das cartas.

## 3. Passo a passo
Rode tudo dentro de `motor/`. Na primeira vez: `npm install` e `pip install numpy pillow`.

1. **Roteiro.** O texto corrido tem que fazer sentido sem nenhuma imagem. Mostre 2 ou 3 opções de gancho e de pergunta final.
2. **Objetos** em `public/objetos/`: retângulo (`carta`, `pilha`, `pacote`, `livro`, `fichario`, `envelope`, `tv`, `celular`, `portatil`, `caixa`) e círculo (`tazo`, `moeda`, `vinil`, `lente`, `cafe`, `botao`).
3. **Objeto novo:** escreva `ob_<nome>()` em `scripts/objetos.py`, registre em `OBJ` e rode `blender --background --factory-startup --python scripts/objetos.py -- nome --previa`. Ou use uma foto sua com `caixa: [x, y, largura, altura]`, de 0 a 1, marcando a parte escura.
4. **JSON.** Copie um modelo da seção 2c e preencha. Cartas ou imagens suas vão em `public/cartas/`.
5. **Conferir antes do render:** `python -I scripts/gerar.py <slug> --quadros` e abra `out/q_<slug>/`.
6. **Render:** `python -I scripts/gerar.py <slug>` (com `--story`, sai também o story). Corrija ou justifique cada `AVISO:`.
7. **Medir:** `python -I scripts/conferir.py <slug>`. Só entregue sem nenhum `RUIM`.

## 4. Campos do JSON
```json
{ "perfil": "neutro", "bpm": 120, "formato": "cheio",
  "post": {"capa": "até 3 palavras", "capaImg": "objetos/carta.jpg", "legenda": "fato + contexto", "pergunta": "a mesma do vídeo", "creditos": "fonte do fato"},
  "cenas": [
    {"tipo":"objetos","ancora":"circulo","anel":true,"linhas":[{"t":"palavra"}],"passos":[{"img":"objetos/tazo.jpg","q":5}]},
    {"tipo":"rajada","palavra":"palavra.","passos":[{"fundo":"papel","estilo":"tinta","q":3}]},
    {"tipo":"limpo","fundo":"gesso","dur":45,"risco":6,"linhas":[{"t":"frase"},{"t":"inteira.","e":"mao","tam":"g"}]},
    {"tipo":"mosaico","dur":60,"linhas":[{"t":"hoje"},{"t":"tudo.","e":"italico","tam":"g","em":15}]},
    {"tipo":"limpo","silencio":true,"dur":60,"linhas":[{"t":"a virada","em":15}]},
    {"tipo":"final","dur":90,"seguir":36,"linhas":[{"t":"comenta aqui","em":15}]} ] }
```
- `q`: duração do passo em quadros (30 = 1 s). `em`: quadro da cena em que a linha aparece. `risco` e `seguir`: quadro em que o risco e o botão entram.
- `e` (letra): `forte`, `italico`, `serifada`, `mao`, `mono`. `tam`: `g`, `m`, `p`. O texto encolhe sozinho para caber.
- **Cartas reais:** `{"tipo":"cartas","linhas":[{"t":"1999.","tam":"g"}],"passos":[{"carta":"cartas/x.png","rotulo":"Base Set · 63/102","fundo":"papel","q":45}]}`. O texto fica acima e o rótulo abaixo, nunca sobre a arte. Sempre com rótulo e com o crédito © em `post.creditos`.
- **Edições novas:**
  - `{"tipo":"cinetica","passos":[{"t":"3\ncartas.","q":15},{"t":"1","q":10,"fundoCor":"acento"}]}` (`fundoCor`: `acento` ou `tinta`; `\n` quebra a linha; pelo menos 6 quadros por palavra)
  - `{"tipo":"pilha","fundo":"madeira","linhas":[...],"passos":[{"carta":"cartas/x.png","q":8}]}` (dê ~20 quadros à última)
  - `{"tipo":"esteira","fundo":"tecido","linhas":[...],"passos":[{"carta":"...","rotulo":"...","q":30}]}`
  - `{"tipo":"dividida","dur":60,"meio":"ou","a":{"carta":"...","nome":"fogo","rotulo":"Charizard","cor":"#c8452e"},"b":{...}}`
  - `{"tipo":"mergulho","dur":60,"fundo":"pedra","carta":"...","foco":[0.5,0.42],"vezes":2.6,"linhas":[...]}` (`foco`: ponto da carta, de 0 a 1)
  - `{"tipo":"ranking","fundo":"papel","passos":[{"carta":"...","rotulo":"...","n":3,"q":30}]}` (sem `n`, conta para trás até 1)
- **Contador:** `"conta": {"de":1999,"ate":2023,"dur":18}` no lugar de `t`. Aceita `pre`, `pos` e `casas` (ex.: `"pre":"US$ ","pos":" mi","casas":1`). O valor inicial já tem que fazer sentido no quadro 0.
- **Digitação:** `"digita": 2` (quadros por letra), com som de tecla. Fica melhor na virada, depois do silêncio.
- `fundo`: `papel`, `gesso`, `sol`, `tecido`, `pergaminho`, `pedra`, `concreto`, `madeira`, `lousa`, `noite`, `led`.
- `estilo` (rajada): `tinta`, `entalhe`, `relevo`, `queimado`, `serifada`, `mao`, `giz`, `maquina`, `led`, `branco`, `bolha`, `carimbo`.
- `formato: "janela"` + `manchete`: quadro 4:5 com uma frase fixa embaixo, como a embalagem do original. Use quando a manchete for mais forte que o filme.
- O som (cliques, batida, crescendo, silêncio) nasce do próprio JSON. Não use o áudio do original.

## 5. Checklist
- [ ] `gerar.py` sem `AVISO`, ou cada aviso justificado.
- [ ] Palavra legível no quadro 0, com fato concreto e fonte.
- [ ] O texto faz sentido lido sozinho, sem as imagens.
- [ ] `conferir.py` sem `RUIM`: texto parado, clarões e silêncio.
- [ ] `RAJADA.jpg` vista quadro a quadro: cada material é diferente do vizinho e a palavra é legível em todos.
- [ ] Texto dentro da forma escura em todos os objetos.
- [ ] Toda frase com 4 palavras ou mais fica pelo menos 1,2 s na tela.
- [ ] Som em -14 ± 1 LUFS e pico abaixo de -1 dB (o `gerar.py` imprime).
- [ ] Final com pergunta, pedido de seguir e a marca certa do perfil. Capa legível em miniatura.
- [ ] Nada copiado do original: texto, imagem, som ou logo.

## 6. Cuidados
- Se o render falhar com "Timed out ... connect to the browser", rode de novo.
- As medidas da âncora precisam ser iguais em `scripts/objetos.py` e `src/Filme.tsx`. Edições, transições, câmeras e temas estão em `src/Edicoes.tsx`.
