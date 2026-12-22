# Match Cuts

**Quando usar:** Ligar dois lugares, épocas ou objetos por forma, gesto ou direção iguais.

**Ritmo:** Corte seco no quadro em que as formas coincidem. Um ou dois por vídeo bastam.

**Efeitos:** `foco` marca o ponto do objeto no original e `ancora` diz onde ele fica na tela. Use a mesma `ancora` nos dois clipes e acerte o tamanho com `zoom`.

**Áudio:** Um som que atravessa o corte ajuda a colar as cenas.

**Exemplo:** Moeda girando, corte, lua cheia no mesmo lugar e tamanho.

```json
[{"arquivo": "moeda.mp4", "ini": 1, "fim": 2, "foco": [0.62, 0.4], "ancora": [0.5, 0.45], "zoom": 1.2},
 {"arquivo": "lua.mp4", "ini": 0, "fim": 1.5, "foco": [0.3, 0.5], "ancora": [0.5, 0.45], "zoom": 1.0}]
```

**Limitações:** Precisa de material gravado ou escolhido para isso. O script alinha posição e escala, mas não acha pares sozinho. Para palavra parada com objetos trocando, use o motor de tipografia desta skill.
