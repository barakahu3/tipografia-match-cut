# Jump Cuts

**Quando usar:** Fala para a câmera com pausas, hesitações e repetições.

**Ritmo:** Tire pausas acima de ~0,35 s, deixando ~0,08 s de folga. Preserve a pausa antes de uma virada ou piada.

**Efeitos:** Corte seco, de preferência alternando com punch-in para o salto parecer intencional.

**Áudio:** Voz em primeiro plano. Cada emenda já recebe um fade de 8 ms contra estalos.

**Exemplo:** `sugerir pausas analise.json --punch` transforma 60 s de fala com respiros em uma sequência contínua.

```json
{"arquivo": "fala.mp4", "ini": 3.12, "fim": 6.48, "foco": [0.5, 0.4]}
```

**Limitações:** Corte demais deixa a fala sem ar. O corte por silêncio não entende sentido: ouça se nenhuma frase mudou de significado. Retomadas e "é..." precisam ser marcados com `"cortar": true` na palavra, em `analise.json`.
