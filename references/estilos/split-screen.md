# Split Screen

**Quando usar:** Comparar, reagir ou mostrar duas ações ao mesmo tempo.

**Ritmo:** 3 a 8 s por composição, para dar tempo de olhar os dois lados.

**Efeitos:** `dividida` com dois lados, `vertical` (um sobre o outro) ou `horizontal`. `divisoria` em pixels.

**Áudio:** `audio_de` escolhe o lado que fala (0 ou 1); `null` deixa mudo.

**Exemplo:** Abertura do pacote em cima, reação embaixo.

```json
{"tipo": "dividida", "orientacao": "vertical", "audio_de": 1, "lados": [{"arquivo": "pacote.mp4", "ini": 0, "fim": 5}, {"arquivo": "reacao.mp4", "ini": 0, "fim": 5}]}
```

**Limitações:** São dois lados por vez, com a duração do mais curto. Em 9:16, lado a lado deixa 540 px para cada um: prefira um sobre o outro. Reação a vídeo de terceiros exige direito de uso.
