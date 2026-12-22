# Velocity Edit

**Quando usar:** Um movimento claro com ponto alto: salto, giro, drible, carta revelada.

**Ritmo:** Rápido, lento no ponto alto, rápido de novo. O lento cai numa batida.

**Efeitos:** `velocidade` como curva `[posição, velocidade]`, com passagem suave entre os pontos. `"suave": true` cria quadros intermediários.

**Áudio:** Música com batida marcada. O som do clipe fica mudo por padrão nas curvas; `"audio": "manter"` acompanha a curva sem mudar o tom.

**Exemplo:** Entra a 2x, cai para 0,4x quando a carta vira e sai a 2x.

```json
{"arquivo": "salto.mp4", "ini": 4, "fim": 7, "velocidade": [[0, 2], [0.5, 0.4], [1, 2]], "suave": true}
```

**Limitações:** Câmera lenta boa pede 60 fps ou mais na gravação. Com 30 fps, abaixo de 0,7x trava, e o `suave` pode deformar mãos, texto e fundos detalhados: confira os quadros. A legenda automática é desligada em clipe com curva.
