# Editar vídeo gravado

Rode dentro da pasta do motor. O script é `scripts/editar.py`; os campos da timeline estão em `timeline.md` e os estilos em `estilos/`.

## Fluxo
1. **Ferramentas:** `python -I scripts/editar.py ferramentas`. Leia `pode`. Se faltar algo, diga o que muda no resultado e peça autorização antes de instalar ou baixar modelo.
2. **Pedido:** formato, duração, estilo, público e de quem é o material. Pergunte só o que não der para deduzir.
3. **Analisar:** `python -I scripts/editar.py analisar VIDEO --saida PASTA`. Abra `contato.jpg` (um quadro a cada `contato_passo_s`) e leia a transcrição. Descreva só o que viu ou leu.
   - `fala: null` quer dizer que não há transcrição: diga o motivo e não escreva legenda por dedução.
   - `foco` sem `--rosto` é estimativa por movimento e detalhe. Com confiança baixa, olhe um quadro e escreva o valor.
   - Corrija palavras erradas em `p` e marque hesitações com `"cortar": true`.
4. **Escolher 1 estilo principal** e no máximo 2 de apoio (tabela no SKILL.md) e ler o arquivo de cada um.
5. **Rascunho de cortes** com `sugerir`:
   - `pausas ANALISE.json [--punch]`: tira silêncios;
   - `melhores ANALISE.json --duracao 30`: dá nota por som, movimento, números e perguntas, e mostra o motivo. É triagem: leia os trechos e decida, porque ele não entende graça nem importância;
   - `batidas ANALISE.json --batidas b.json --cada 2`: corta na música (antes: `batidas MUSICA --saida b.json`).
6. **Revisar a timeline:** começo forte, sentido preservado, `direitos` e `licenca` preenchidos com informação do usuário. Não invente autorização.
7. **Montar:** `python -I scripts/editar.py montar timeline.json --saida SAIDA [--formatos 9:16,1:1]`. Em render longo, rode em segundo plano. Sai `FINAL.mp4`, `timeline.json`, `comandos.sh` e, se houver, `legendas.srt`.
8. **Conferir:** `python -I scripts/editar.py conferir SAIDA/9x16/FINAL.mp4 --timeline SAIDA/9x16/timeline.json`. Sem nenhum `RUIM`. Abra `FOLHA.jpg` e quadros dos momentos com legenda, zoom e enquadramento.
9. **Entregar** com: duração antes e depois, o que saiu, palavras corrigidas, estilo usado e o que não foi possível verificar (você não ouve o som).

## Sem renderizar
`montar --so-comandos` grava a timeline e o `comandos.sh` sem precisar de ffmpeg aqui. Diga claramente que o vídeo **não** foi gerado. O arquivo usa bash (no Windows, Git Bash) e os caminhos deste computador; em outro, ajuste os caminhos. Nesse modo, o volume é ajustado em uma passada, com menos precisão.

## Regras
- **Originais:** o script só lê. Ele recusa saída na pasta do original e compara a assinatura dos arquivos antes e depois.
- **Mídia:** só o que o usuário tem direito de usar. Música da biblioteca do app deve ser posta no próprio app; para conta comercial, confira a licença.
- **Sem promessa:** estilo não garante alcance. Não prometa viralização nem invente números.
- **Sentido:** não junte falas para a pessoa dizer o que não disse.
- **Tendências:** só pesquise quando o usuário pedir algo atual. Anote link, data e tipo da fonte em `fontes.md`, separando fonte oficial de blog.
- **Zona segura no 9:16:** texto entre 12% e 78% da altura, longe da borda direita. É uma margem de trabalho; os botões mudam conforme app e versão.
