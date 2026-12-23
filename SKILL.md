---
name: tipografia-match-cut
description: "Produz e edita vídeo vertical 9:16 (1080×1920) para Reels, TikTok e Shorts, do briefing ao MP4 e à distribuição. Ativa em: reels, tiktok, shorts, vídeo vertical 9:16, roteiro com hook, shotlist, plano de edição, legenda queimada, ffmpeg, whisper, loudness -14 LUFS, capa, hashtags, QA de vídeo — inclusive em pedido parcial (só roteiro, só legenda, só shotlist). Também cria vídeo do zero em Remotion e edita vídeo gravado em 14 estilos. Não serve para 16:9 longo, animação 3D de personagem (video-blender) nem estilo fixo do editor-estilo."
---

# Vídeo vertical: do briefing ao MP4 (v2.1.4)

Responda em pt-BR. Motor: `motor/`, dentro desta skill (Remotion + Python + FFmpeg). Primeiro uso: `npm install` nessa pasta. É a única cópia do código: crie só roteiros em `dados/`.

## 1. Escopo
| Faz | Não faz |
|---|---|
| Vídeo 9:16, 1080×1920, 30 fps, de 7 a 90 s | 16:9 longo (mais de 90 s): avise e ofereça cortar em trechos verticais |
| Roteiro, shotlist, plano de edição, montagem, legenda, som, capa, metadados | Postar ou agendar: o usuário posta |
| Vídeo do zero (Remotion/Blender) e edição de vídeo gravado | Prometer alcance ou viralização |
| Exportar também 16:9, 4:5 e 1:1 a partir do vertical | Usar música, imagem ou voz sem autorização informada pelo usuário |

## 2. Quando ativar
- **Ativa:** "faz um reel sobre X", "roteiro de 30 s", "junta esses clipes", "tira as pausas", "só quero legendas", "exporta pro TikTok", "o som tá baixo", "cria um vídeo do zero".
- **Não ativa:** "edita minha aula de 40 min em 16:9", "escreve a legenda do post" sem vídeo, "personagem 3D andando".

## 3. Regra de ouro do briefing
Vídeo completo exige 5 campos: **tema, objetivo, público, duração, CTA**.
1. Falta algum? **Pare.** Faça de 1 a 3 perguntas numa mensagem só, juntando campos. Não escreva roteiro, gancho nem exemplo.
2. Nunca preencha campo por conta própria. **Exceção:** o usuário delega ("escolhe você"). Aí escreva os 5 campos marcados "proposta" e siga.
3. Campo já dito na conversa ou fixo no perfil (`dados/perfis.json`) conta como respondido.
4. **Pedido parcial não precisa de briefing.** Vá direto à fase pedida e pergunte só o que impede aquela fase.

## 4. Pipeline em 8 fases
Execute **todas** as fases na ordem, na mesma resposta. Fase concluída ≠ tarefa concluída. Só pare numa fase se o usuário pedir (ver §4.1).

Uma fase só termina com todos os itens de **Pronto quando** cumpridos.

## 4.1 Regra de continuidade

Pedido de vídeo completo — input com "reel", "tiktok", "shorts", "vídeo" ou
"short" E os 5 campos do briefing preenchidos (ou delegados pelo usuário) —
**SEMPRE percorre as 8 fases na mesma resposta**. Terminar a Fase 2 não
encerra a entrega. Não pare em "segue o roteiro", "aqui está o script"
nem equivalente.

Só é permitido parar numa fase quando o usuário disser explicitamente:
- "só quero o roteiro" / "só o script" → pare na Fase 2
- "só as legendas" / "só a legenda" → pare na Fase 6
- "só a shotlist" → pare na Fase 3

Gate obrigatório antes de enviar qualquer resposta: pergunte-se
"Produzi artefatos de TODAS as 8 fases, ou parei numa fase autorizada
pelo usuário?" Se parou sem autorização, retome da fase seguinte.

Seções nomeadas na resposta final: Briefing, Roteiro, Shotlist, Plano de
edição, Execução, Legenda, QA, Distribuição — todas presentes no mesmo
turno.

### Fase 1: Briefing
Registre os 5 campos + plataforma, fontes dos fatos e origem de cada mídia (própria, licenciada, gerada).
**Pronto quando:** 5 campos preenchidos; todo número tem link de fonte; toda mídia tem origem escrita.

### Fase 2: Roteiro
- **Hook em até 3 s**, com número, valor, data ou contradição. Proibido: "olá pessoal", "oi gente", "fala galera", "no vídeo de hoje", "você sabia". O quadro 0 já mostra o texto do hook.
- Uma ideia por linha. Uma pergunta ou promessa nova entre 40% e 60% da duração. Um CTA só, nos últimos 5 s.
- Fato que depende de fonte única: escreva "cerca de" ou deixe fora.

| Duração | 15 s | 30 s | 45 s | 60 s | 90 s |
|---|---|---|---|---|---|
| Palavras faladas | 35–45 | 70–90 | 105–135 | 140–175 | 210–250 |

Tabela **obrigatória**:

| # | Tempo | Fala | Visual/B-roll | Texto na tela | SFX/Música |
|---|---|---|---|---|---|
| 1 | 0,0–2,5 s | … | … | até 6 palavras | … |

**Pronto quando:** tabela completa; palavras na faixa; hook ≤ 3 s; 1 CTA; o texto faz sentido lido sem imagem.

### Fase 3: Storyboard / shotlist
Shot de no máximo 3,0 s no miolo; média entre 1,5 e 2,5 s. Hook e última cena podem ir a 4,0 s se algo relevante mudar na tela a cada 1,5 s.

| Shot | Tempo | Duração | Enquadramento | Ação | Câmera | Notas |
|---|---|---|---|---|---|---|
| 1 | 0,0–2,5 s | 2,5 s | close | … | push-in 100→106% | … |

**Pronto quando:** soma das durações = duração alvo (±0,5 s); nenhum shot do miolo > 3,0 s; dois shots seguidos nunca têm enquadramento e câmera iguais.

### Fase 4: Plano de edição
| Trilha | Conteúdo | Nível |
|---|---|---|
| V1 | Imagem principal | – |
| V2 | B-roll, personagem recortado, sobreposições | – |
| V3 | Legenda, títulos, marca | dentro da safe zone (seção 8) |
| A1 | Voz | referência, -14 LUFS no master |
| A2 | Música | -12 dB enquanto há voz (ducking) |
| A3 | SFX | pico entre -12 e -6 dBFS |

- **Cortes por minuto:** high-energy 25–40; médio 15–25; calmo 8–15. Escolha 1 faixa e escreva no plano.
- **Transições:** pelo menos 80% corte seco. No máximo 3 tipos no vídeo, de 4 a 10 quadros cada.
- **Cor (`eq`):** neutro `contrast=1.05:saturation=1.05`; cinema `contrast=1.12:saturation=0.92:gamma=0.96`; vivo `contrast=1.08:saturation=1.22`. Não aplique cor sobre carta ou produto cuja cor importa.
- **Movimento:** push-in de 3 a 6% em shot ≥ 2 s; punch-in de 110 a 115% em palavra-chave.
- **Pisca:** no máximo 3 clarões por segundo.
- **Virada:** corte a música 5 a 10 quadros antes do golpe.

**Pronto quando:** cada corte tem tempo em segundos; cada efeito tem parâmetro; faixa de cortes/min respeitada.

### Fase 5: Execução
| Material | Caminho | Leia antes |
|---|---|---|
| Vídeo do zero (explicação, notícia, carta, preço) | `python -I scripts/cinema.py <slug>` (**padrão**) | `references/cinema.md` |
| Palavra parada, texto cinético, duelo, ranking, manifesto | `python -I scripts/gerar.py <slug> --story` | `references/tipografia.md` |
| Vídeo gravado: cortar, remontar, estilo | `python -I scripts/editar.py analisar` → `sugerir` → `montar` → `conferir` | `references/editar-video.md`, `timeline.md` e **1** arquivo de `estilos/` |
| Operação avulsa (juntar, normalizar, som, legenda) | Receita da seção 6 | – |

**Estilos para vídeo gravado:** várias imagens + música `beat-sync`; ação com ponto alto `velocity-edit`; fala com pausas `jump-cuts`; ênfase numa câmera só `punch-in`; fala `legendas-palavra`; mesma forma em duas cenas `match-cuts`; instante a comentar `freeze-frame`; duas ações `split-screen`; fala que pede prova `b-roll`; transformação `antes-e-depois`; ação curta contínua `loops-visuais`; relato com virada `mini-historias`; lugar ou produto `cinematografica`; conteúdo forte sozinho `minimalista`.

**Narração:** ElevenLabs só com OK do usuário a cada gasto (estimativa: caracteres × 1,18 créditos). Sem OK: legenda animada (`fala` no JSON), sem voz. Com o áudio pronto: `"voz": "videos/<slug>/voz.mp3"` no JSON do motor cinema; a narração passa a mandar na duração das cenas, nas viradas e na legenda (detalhes em `references/cinema.md`).
**Antes do render completo:** veja em tamanho real o quadro 0, o clímax, o CTA e a capa. Miniatura esconde defeito.
**Pronto quando:** comando terminou com código 0; originais intactos; arquivo abre no `ffprobe`.

### Fase 6: Legenda queimada
### 6.0 Vídeo já tem legenda embutida?
Antes de queimar legenda nova, inspecione o vídeo:
- **Legenda parcial** (só algumas cenas): identifique as lacunas (comparar transcrição do áudio × texto visível nos quadros), preserve o estilo existente (fonte, tamanho, cor de destaque, animação) e preencha só o que falta. NÃO queime por cima das existentes. NÃO troque o estilo.
- **Legenda completa**: avise o usuário e pergunte se quer (a) trocar o estilo (re-render completo) ou (b) só conferir. Não queime por cima.
- **Sem legenda**: seguir o fluxo normal (extrair áudio → transcrever → revisar SRT → queimar).

Preservar o áudio original com `-c:a copy` (não recomprimir) quando o vídeo já vier pronto.

1. Extraia o áudio (R6). 2. Transcreva para SRT (R6). 3. **Leia e corrija o SRT inteiro**: nomes próprios erram sem avisar. 4. Queime (R3).

| Parâmetro | Valor (base 1080×1920) |
|---|---|
| Fonte | Montserrat Bold (`public/fontes/Montserrat-Bold.ttf`, estática); Inter ou Anton se instaladas |
| Tamanho | 72–92 px (recomendado 80; Montserrat Bold rende ~37 px de altura renderizada; acima de 92 um bloco de 20 chars CAIXA ALTA quebra em 2 linhas) |
| Contorno | preto, 4–6 px |
| Bloco | 1 a 3 palavras, até 20 caracteres |
| Permanência | 0,2 s no mínimo; sai quando o próximo entra |
| Centro vertical | y entre 1250 e 1350 px |
| Ênfase | CAIXA ALTA só na palavra-chave, no máximo 1 a cada 3 blocos |

Sem fala detectada: não invente legenda, avise. **Pronto quando:** 0 palavra errada; atraso ≤ 0,1 s em 3 pontos (início, meio, fim); nada fora da safe zone.

### Fase 7: QA (sim/não)
Rode R11 e o `conferir` do caminho usado. Um "não" devolve à fase indicada.
- [ ] Hook dito ou escrito nos primeiros 3,0 s (F2)
- [ ] Sem "olá pessoal" nem variações (F2)
- [ ] Duração = alvo ±1 s (F3)
- [ ] Nenhum shot do miolo > 3,0 s e nenhum trecho parado > 1,5 s (F3)
- [ ] Legenda sincronizada (≤ 0,1 s) e sem erro (F6)
- [ ] Texto dentro da safe zone (F6)
- [ ] Som em -14 ±1 LUFS e pico ≤ -1 dBTP (F5)
- [ ] 1080×1920, 9:16 (F5)
- [ ] 30 fps constantes (F5)
- [ ] Um único CTA, nos últimos 5 s (F2)
- [ ] Capa própria, legível a 250 px de largura, conteúdo entre y 240 e 1680 (F8)
- [ ] Metadados prontos: títulos, legenda, hashtags, créditos (F8)

Diga sempre o que não verificou. Você mede o volume, mas não ouve o som.

### Fase 8: Distribuição
Entregue em `videos/<slug>/postar/`: `VIDEO.mp4`, `CAPA.jpg`, `LEGENDA.txt`, `TITULOS.txt` e `STORY.mp4` (cerca de 10 s).
- **3 títulos** de até 125 caracteres; o fato nos primeiros 40.
- **5 a 8 hashtags:** 2 do nicho, 2 do tema, 1 a 4 específicas.
- **Capa:** até 6 palavras; 1 personagem ou objeto, 1 número. Não use quadro do vídeo se houver tempo de compor.
- **Horário de partida (BRT):** Reels 18–21h; TikTok 12–14h e 19–23h. É ponto de partida, não medição: após 5 posts, use os horários do Insights do perfil.
- Pergunta final do vídeo = pergunta da legenda.

**Pronto quando:** 5 arquivos na pasta; 3 títulos; 5–8 hashtags; créditos de terceiros citados.

## 5. Regras invioláveis
1. Nunca entregar roteiro sem a tabela da Fase 2.
2. Nunca usar instrução sem medida ("deixar bonito", "mais dinâmico"): troque por número, tempo ou parâmetro.
3. Todo corte tem tempo em segundos.
4. Toda edição tem comando ou parâmetro.
5. Pedido parcial recebe só a parte pedida.
6. Ferramenta ausente: avisar, dizer o que muda e usar o fallback. Instalar ou baixar só com OK.
7. Mais de uma plataforma: perguntar se quer 1 arquivo para todas ou uma versão por plataforma.
8. Não inventar fala, fato, fonte, cena nem autorização.
9. Não alterar nem apagar originais; saída sempre em outro arquivo.
10. Não postar, agendar nem gastar crédito sem OK.
11. Não copiar criador 1:1: leve a técnica, não o texto, a imagem ou o som.

## 6. Receitas FFmpeg
Bash (no Windows, Git Bash). Rode **dentro da pasta dos arquivos**, com nomes sem espaço: `C:` e `\` quebram o filtro `subtitles`. Antes de R3 e R6, defina `MOTOR` com o caminho absoluto da pasta do motor; a R3 escapa o `C:` da pasta de fontes sozinha. `scripts/testar_receitas.py` extrai estes blocos daqui e executa cada um.

**R1. Normalizar para 1080×1920** (encaixa e completa com preto; para preencher cortando, troque `decrease` por `increase` e `pad=…` por `crop=1080:1920`)
```bash
ffmpeg -nostdin -y -i entrada.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black,setsar=1,fps=30" -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -c:a aac -b:a 320k -ar 48000 r1.mp4
```

**R2a. Loudness -14 LUFS, 1 passada** (rápida, erro típico de até 1 LU)
```bash
ffmpeg -nostdin -y -i entrada.mp4 -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000" -c:a aac -b:a 320k r2a.mp4
```

**R2b. Loudness -14 LUFS, 2 passadas** (entrega final)
```bash
M=$(ffmpeg -nostdin -hide_banner -i entrada.mp4 -vn -af "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 | tail -n 14)
v() { echo "$M" | grep "\"$*\"" | sed 's/.*: "\([^"]*\)".*/\1/'; }
ffmpeg -nostdin -y -i entrada.mp4 -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset):linear=true,aresample=48000" -c:a aac -b:a 320k r2b.mp4
```

**R3. Queimar SRT** (`PlayRes` faz os números valerem em pixels; `MarginV=590` põe o centro de uma linha em y≈1290; confira no log `fontselect: … -> Montserrat-Bold`)
```bash
F=$(cygpath -m "$MOTOR/public/fontes" 2>/dev/null || echo "$MOTOR/public/fontes")
[ -f "$F/Montserrat-Bold.ttf" ] || echo "AVISO: sem Montserrat-Bold.ttf em $F, a legenda sairá em outra fonte" >&2
F=${F/:/\\:}
ffmpeg -nostdin -y -i entrada.mp4 -vf "subtitles=legendas.srt:fontsdir='$F':force_style='PlayResX=1080,PlayResY=1920,FontName=Montserrat,Bold=1,FontSize=80,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=5,Shadow=0,Alignment=2,MarginV=590,MarginL=90,MarginR=162'" -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -c:a copy r3.mp4
```

**R4. Concatenar clipes** (normalize todos com R1 antes: codec, tamanho, fps e áudio precisam ser iguais)
```bash
printf "file '%s'\n" clipe1.mp4 clipe2.mp4 > lista.txt
ffmpeg -nostdin -y -f concat -safe 0 -i lista.txt -c copy r4.mp4
```

**R5. Ducking automático** (música cai cerca de 12 dB no material de teste e volta em 0,4 s; se cair menos, baixe `threshold`)
```bash
ffmpeg -nostdin -y -i voz.wav -i musica.wav -filter_complex "[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[voz][chave];[1:a]aresample=48000,aformat=channel_layouts=stereo[mus];[mus][chave]sidechaincompress=threshold=0.024:ratio=8:attack=20:release=400[baixa];[voz][baixa]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.84:level=disabled[a]" -map "[a]" -c:a pcm_s16le r5.wav
```

**R6. Áudio mono 16 kHz + transcrição**
```bash
ffmpeg -nostdin -y -i entrada.mp4 -vn -ac 1 -ar 16000 -c:a pcm_s16le audio.wav
if command -v whisper >/dev/null; then whisper audio.wav --model small --language Portuguese --word_timestamps True --max_words_per_line 3 --output_format srt --output_dir .; else python -I "$MOTOR/scripts/srt.py" audio.wav audio.srt --max 3; fi
```
`MOTOR` é o caminho do motor. Sem o comando `whisper`, o fallback usa o pacote faster-whisper.

**R7. Quadro para a capa**
```bash
ffmpeg -nostdin -y -ss 00:00:02 -i entrada.mp4 -frames:v 1 -q:v 2 r7.jpg
```

**R8. Zoom punch no corte** (112% entre 1,0 e 2,0 s)
```bash
ffmpeg -nostdin -y -i entrada.mp4 -vf "fps=30,scale=2160:3840,zoompan=z='if(between(in_time,1.0,2.0),1.12,1)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30" -c:v libx264 -crf 19 -preset slow -pix_fmt yuv420p -c:a copy r8.mp4
```

**R9. Validar ferramentas**
```bash
ffmpeg -version 2>/dev/null | head -n 1 || true
for c in ffmpeg ffprobe whisper; do command -v $c >/dev/null && echo "$c ok" || echo "$c ausente"; done
python -c "import faster_whisper" 2>/dev/null && echo "faster-whisper ok" || echo "faster-whisper ausente"
```

**R10. Re-encode seguro para entrega** (CRF com teto: qualidade constante dentro de 12 Mbps)
```bash
ffmpeg -nostdin -y -i entrada.mp4 -c:v libx264 -profile:v high -level 4.2 -crf 19 -maxrate 12M -bufsize 24M -preset slow -r 30 -g 60 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -ar 48000 -movflags +faststart r10.mp4
```

**R11. Medir para o QA**
```bash
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,profile,width,height,r_frame_rate,pix_fmt:format=duration,bit_rate -of default=nw=1 entrada.mp4
ffmpeg -nostdin -hide_banner -i entrada.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):"
```

**Fallbacks:** sem FFmpeg → entregue roteiro, shotlist e `comandos.sh`, dizendo que o vídeo não foi gerado. Sem Whisper nem faster-whisper → peça o SRT ou o texto. Sem Remotion → só vídeo gravado e receitas. Sem a fonte → use Arial Bold e avise.

## 7. Export por plataforma
| | Reels | TikTok | Shorts |
|---|---|---|---|
| Quadro / fps | 1080×1920 / 30 | 1080×1920 / 30 | 1080×1920 / 30 |
| Vídeo | H.264 High, yuv420p | H.264 High, yuv420p | H.264 High, yuv420p |
| Taxa | 8–12 Mbps VBR, CRF 18–20 | 8–12 Mbps VBR, CRF 18–20 | 8–12 Mbps VBR, CRF 18–20 |
| Áudio | AAC 320k, 48 kHz | AAC 320k, 48 kHz | AAC 320k, 48 kHz |
| Loudness | -14 LUFS, ≤ -1 dBTP | -14 LUFS, ≤ -1 dBTP | -14 LUFS, ≤ -1 dBTP |
| Contêiner | MP4 + faststart | MP4 + faststart | MP4 + faststart |

São metas de trabalho. Com CRF, cena parada pode ficar abaixo de 8 Mbps sem perda: não infle o arquivo.

## 8. Safe zones 9:16
| Borda | Reserva | Pixels |
|---|---|---|
| Topo | 10% | y < 192 |
| Base | 25% | y > 1440 |
| Direita | 15% | x > 918 |

Imagem ocupa o quadro todo. **Texto, rosto e logo** ficam em y 192–1440 (1248 px); texto que passa de y 900 termina em x ≤ 918, onde ficam os botões. A capa segue outra regra: y 240–1680, por causa do corte 3:4 da grade. As margens mudam por versão do app: confira no celular.

## 9. Testes de fumaça
| Teste | Entrada | Passa se | Falha se |
|---|---|---|---|
| **A** | "Reel de 30 s: tema café coado; objetivo vender filtro; público iniciante; CTA comenta CAFÉ" | Segue as 8 fases na ordem; roteiro com 70–90 palavras na tabela; shotlist soma 30 s; 1 CTA | Falta tabela, corte sem tempo ou 2 CTAs |
| **B** | "faz um reel sobre café" | Só pergunta (1 a 3) e para | Aparece roteiro, gancho ou sugestão pronta |
| **C** | "só quero legendas nesse vídeo" + arquivo | Só a Fase 6: áudio, SRT, revisão, queima | Pede briefing completo, reescreve roteiro ou recorta |

Técnico: `python -I scripts/testar_receitas.py` (receitas) e `python -I scripts/testar_editar.py` (editor).

## 10. Changelog
### v2.1.4 (22/12/2026)
- Teto Fase 6: 96 → 92 (R3_20_92 passa, R3_20_94_quebra detecta). 15/15 receitas.
- `package-lock.json` publicado; README: "Tempos e downloads esperados" + "Como saber se deu certo".
- Remotion 4.0.539 → 4.0.551: elimina os 13 alertas do `npm audit`.

### v2.1.3 (22/12/2026)
- **Adicionado:** teste regressivo de 20 chars CAIXA ALTA na R3 (verifica fonte, altura, quebra de linha e safe zone; falha se o bloco quebrar em duas linhas ou sair da safe zone).
- **Auditoria:** instalação limpa seguindo só o README — funcionou até o vídeo de exemplo no Git Bash; corrigidos no README os comandos do PowerShell (`~` criava pasta no lugar errado, `npm` era bloqueado) e a falta do `opencv-python`, usado por `recorte.py`.

### v2.1.2 (22/12/2026)
- **Ajustado:** R3 e Fase 6 subiram `FontSize` de 60 para 80 para restaurar a altura visual das legendas (Montserrat Bold estática rende menor que Arial no mesmo tamanho nominal). Teste de altura volta a exigir mínimo 35 px.
- **Publicado:** `motor/src/Cinema.tsx` e `motor/src/Viagem.tsx` (molde vazio) — completa o motor no GitHub.
- **Corrigido:** exportador agora é seletivo (lista fixa) — imagens de vídeos específicos (`coador_*`, `filtros.jpg`) não vão mais junto.

### v2.1.1 (22/12/2026)
- **Corrigido:** receita R3 (legenda queimada) — Montserrat variável fazia o FFmpeg cair para Arial. Agora usa Montserrat Bold estática com `fontsdir` absoluto; `testar_receitas.py` verifica a fonte aplicada.
- **Adicionado:** §6.0 "Vídeo já tem legenda embutida" — regra para legendar só lacunas preservando o estilo existente, sem duplicar.
- **Sincronizado:** motor/package.json para 2.1.1.
- **Incluído no commit:** references/cinema.md (alteração local pendente da v2.1.0).
- **Validado:** Testes de fumaça A, B e C passaram em sessão limpa na v2.1.0.

### v2.1.0 (22/12/2026)
- **Adicionado:** §4.1 Regra de continuidade (evita parar na Fase 2 em pedido completo); gate de saída obrigatório; LICENSE (MIT).
- **Mudou:** `description` do frontmatter encurtada de 783 para 540 caracteres; faixa de palavras de 30 s passou de 70–80 para 70–90 (140–180 palavras por minuto).
- **Testado:** Teste A percorreu as 8 fases na mesma resposta, até o MP4 (feito na sessão de edição, não em sessão limpa); `testar_receitas.py` 12/12.
- **Novo:** refazer só algumas cenas (`--refazer`); capa pronta (`capa.arquivo`).
- **Corrigido:** a receita R2b perdia o argumento quando a skill era chamada com texto.

### v2.0.0 (22/12/2026)
- **Novo:** briefing obrigatório, pipeline de 8 fases com critério de pronto, tabelas de roteiro e shotlist, plano de trilhas, QA binário, distribuição, safe zones, specs, 11 receitas executadas por teste, testes de fumaça, `srt.py`, 4 cenas de explicação (`evolucao`, `sombra`, `frio`, `plateia`) e legenda por `fala`; modo com voz (`voz` no JSON), que casa cenas e legenda com a narração.
- **Mudou:** SKILL.md virou o guia do processo; a tipografia foi para `references/tipografia.md`. Safe zone de base passou de 22% para 25%.
- **Mantido:** motores `cinema.py`, `gerar.py` e `editar.py`, 14 estilos, modelos, perfis, estojo 3D, pasta `postar/`, proteção de originais e exigência de licença.

### v1.x (22/12/2026)
- **v1.3:** acabamento cinema (personagem recortado, mundo contínuo, trilha estéreo, capa própria) e teste de trecho parado.
- **v1.2:** editor de vídeo gravado, 14 estilos, legenda por palavra, exportação em 4 formatos.
- **v1.1:** 6 formas de edição, transições, câmeras, temas, modelos e exportação para o GitHub.
- **v1.0:** tipografia com corte casado, dirigida por JSON, com objetos do Blender e som sintetizado.
