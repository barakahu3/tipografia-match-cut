# Legendas animadas palavra por palavra

**Quando usar:** Quase todo vídeo com fala: muita gente assiste sem som.

**Ritmo:** 1 a 3 palavras por vez; a palavra falada acende.

**Efeitos:** Letra grossa com contorno, uma cor de destaque. `y` em torno de 0,70 no 9:16.

**Áudio:** A transcrição sai da voz original, então ela precisa estar limpa.

**Exemplo:** "SÓ **UMA**" com a palavra da vez em amarelo.

```json
"legendas": {"max": 3, "y": 0.70, "destaque": "#FFD400", "maiusculas": true, "modo": "palavra"}
```

**Limitações:** A transcrição erra nomes próprios, gírias e números. Ela também erra com confiança alta, então leia a transcrição inteira e compare com o roteiro, se houver. Comece pelas palavras em `fala_revisar` e corrija o campo `p` em `analise.json`, ouvindo o trecho; não complete por dedução. Não use se o vídeo já tiver legenda queimada.
