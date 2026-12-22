# Campos da timeline (`editar.py montar`)

Caminhos relativos partem da pasta do JSON. Tempos em segundos. `foco` e `ancora` vão de 0 a 1.

| Campo | O que é |
|---|---|
| `direitos` | **Obrigatório.** De quem são os vídeos ou a autorização |
| `formato` / `fps` | `9:16`, `16:9`, `4:5`, `1:1` / padrão 30 |
| `clipes` | Lista na ordem de exibição |
| `analises` | `{arquivo original: analise.json}`; de onde vêm as palavras da legenda |
| `cor` | `neutro`, `auto`, `cinema`, `quente`, `frio`, `vivo`, `pb` ou `{"base": "...", "brilho": 0, "contraste": 1, "saturacao": 1, "gama": 1}` |
| `barras` | Proporção da imagem entre barras pretas (ex.: 2.39) |
| `legendas` | `fonte`, `tam`, `cor`, `destaque`, `y`, `max`, `maiusculas`, `modo` (`palavra` ou `bloco`) |
| `textos` | `{"t", "ini", "fim", "x", "y", "tam", "cor", "caixa", "anima"}` |
| `broll` | Clipe ou imagem + `em` (segundo da edição) e `dur` |
| `musica` | `arquivo`, **`licenca` (obrigatória)**, `volume`, `inicio`, `abaixa`, `some` |
| `audio` | `voz` (filtro e compressor, padrão ligado), `limpar_ruido`, `volume`, `lufs` (padrão -14) |

**Clipe:** `arquivo`, `ini`, `fim`, `velocidade` (número ou curva), `suave`, `congela`, `zoom` (número, `[de, até]` ou `"soco"`), `foco`, `ancora`, `trilha` (`[[t, x, y], ...]`, acompanha o assunto), `enquadre` (`cortar`, `borrado`, `caber`), `cor`, `audio` (`manter`, `mudo`), `entra` (`{"tipo", "dur"}`).
**Imagem:** `{"tipo": "imagem", "arquivo", "dur", "zoom"}`. **Dividida:** `{"tipo": "dividida", "orientacao", "lados": [clipe, clipe], "audio_de", "divisoria"}`.
**Transições (`entra`):** `dissolver`, `preto`, `branco`, `empurra`, `sobe`, `varre`, `zoom`, `circulo`, `borrao`. Elas encurtam o total, porque os dois clipes se sobrepõem.

**Enquadrar o mesmo vídeo em outro formato:** `--formatos 9:16,1:1`. O `foco` vale para todos; confira cada um.
