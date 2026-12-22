# Freeze Frame

**Quando usar:** Apresentar alguém, marcar a virada ou comentar um instante.

**Ritmo:** 0,8 a 2 s, no máximo uma ou duas vezes.

**Efeitos:** `congela` segura o quadro e um item de `textos` identifica. Combine com `"zoom": "soco"`.

**Áudio:** O som do clipe para junto; um efeito autorizado marca a parada.

**Exemplo:** Carta sai do pacote, congela 1,5 s: "ERA ESSA".

```json
{"arquivo": "pacote.mp4", "ini": 10, "fim": 13, "congela": {"em": 1.4, "dur": 1.5}}
```

**Limitações:** Escolha um quadro nítido, porque o borrão de movimento fica parado na tela. `em` conta segundos do material dentro do clipe, antes da mudança de velocidade.
