# Beat Sync

**Quando usar:** Montagem de imagens sem fala: viagem, produto, abertura de pacotes, retrospectiva.

**Ritmo:** Um corte por batida em trecho forte; a cada 2 ou 4 batidas em trecho calmo. Varie: tudo na mesma cadência cansa.

**Efeitos:** Corte seco. `"zoom": "soco"` só nas batidas mais fortes (campo `forca` do `batidas.json`).

**Áudio:** A música manda: `volume` 1.0 e clipes com `"audio": "mudo"`. Precisa de licença preenchida.

**Exemplo:** 12 cartas em 6 s a 120 BPM, uma por batida, com pausa de duas batidas na última.

```json
{"arquivo": "a.mp4", "ini": 2.0, "fim": 2.5, "audio": "mudo", "zoom": "soco"}
```

**Limitações:** O detector acha a pulsação, não o refrão. Confiança abaixo de 0,3, rubato ou troca de andamento pedem conferência de ouvido. Pode errar para o dobro ou a metade do BPM: ajuste com `--cada`.
