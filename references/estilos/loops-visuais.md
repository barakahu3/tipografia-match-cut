# Loops visuais

**Quando usar:** Vídeo curto de ação contínua, satisfatório ou com frase que recomeça.

**Ritmo:** 6 a 15 s, sem despedida no fim.

**Efeitos:** Termine num quadro igual ao primeiro: use o mesmo trecho no começo e no fim, cortando o fim logo antes do ponto em que o vídeo começa.

**Áudio:** Música cortada em número inteiro de compassos e `"some": 0.05`.

**Exemplo:** Começa em 2,0 s do material, dá a volta e termina em 2,0 s.

```json
[{"arquivo": "a.mp4", "ini": 2, "fim": 8}, {"arquivo": "a.mp4", "ini": 0, "fim": 2}]
```

**Limitações:** `conferir` mede a diferença entre o último e o primeiro quadro (abaixo de 12 emenda bem), mas não julga movimento nem som. Assista à repetição.
