# Punch-in

**Quando usar:** Dar ênfase a uma palavra ou disfarçar um jump cut com uma câmera só.

**Ritmo:** Um a cada 3 a 6 s; no começo da palavra forte, não no meio.

**Efeitos:** Zoom fixo de 1,10 a 1,25; `[1, 1.08]` para aproximação lenta; `"soco"` para tranco que volta.

**Áudio:** Opcional: um efeito curto autorizado, baixo.

**Exemplo:** "custou DOIS milhões": zoom 1,15 em "dois".

```json
{"arquivo": "fala.mp4", "ini": 6.48, "fim": 8.9, "zoom": 1.15, "foco": [0.5, 0.35]}
```

**Limitações:** Zoom perde nitidez: em 1080p, evite passar de 1,25. O script avisa quando o material fica pequeno. Confira se não cortou testa ou texto da tela.
