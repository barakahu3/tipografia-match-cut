# Edição cinematográfica

**Quando usar:** Lugar, produto, retrato, abertura de série.

**Ritmo:** Planos de 2 a 5 s, com respiro. Corte no movimento.

**Efeitos:** `"cor": "cinema"`, barras, aproximação lenta e poucas transições `dissolver` ou `preto`.

**Áudio:** Som ambiente presente, música crescendo devagar.

**Exemplo:** Três planos do mesmo lugar: aberto, médio, detalhe.

```json
"cor": {"base": "cinema", "contraste": 1.05}, "barras": 2.39
```

**Limitações:** Cor não conserta luz ruim. Barras em 9:16 roubam área: use proporção 1.0 a 1.3 ou nenhuma. Não converte imagem LOG de câmera.
