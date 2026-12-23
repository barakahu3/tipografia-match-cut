# Edição de vídeo e tipografia com corte casado

> **v2.1.4** — Remotion atualizado (sem alertas no `npm audit`), versões travadas e guia para conferir a instalação.

Skill para o Claude Code que leva um vídeo vertical do briefing ao MP4: roteiro, plano de edição, montagem, legenda, som, capa e textos do post. São três caminhos:

- **Cinema** (`cinema.py`): vídeo do zero com profundidade, câmera e trilha própria. Aceita uma narração pronta, que passa a mandar no tempo das cenas.
- **Tipografia** (`gerar.py`): texto parado no centro, objetos e materiais trocando em volta, com o som na mesma grade.
- **Vídeo gravado** (`editar.py`): cortes, legenda por palavra, som e 14 estilos.

Nenhum serviço pago é obrigatório.

## Editar vídeo gravado
Análise de cenas e falas, corte de pausas, corte na batida, curvas de velocidade, legenda palavra por palavra, som, cor, enquadramento vertical e exportação em 9:16, 16:9, 4:5 e 1:1, com 14 estilos documentados em `references/estilos/`. Precisa só de Python, `numpy` e `ffmpeg`; `faster-whisper` é opcional, para transcrever.

```
cd motor
python -I scripts/editar.py ferramentas
python -I scripts/testar_editar.py
```

## Criar tipografia do zero
- 11 tipos de cena, além do encerramento: corte casado, rajada, frase, cartas, mosaico, cinética, pilha, esteira, tela dividida, mergulho em detalhe e ranking.
- 6 transições, 4 movimentos de câmera e 4 temas visuais.
- 5 modelos de roteiro para preencher.
- Avisos automáticos de roteiro e medição do vídeo pronto (texto parado, clarões, silêncio, volume).
- Entrega em `postar/`: vídeo, capa, legenda e, se quiser, story.

## Instalação

### Pelo Claude Code (mais fácil)
Só o [Claude Code](https://claude.com/claude-code) precisa estar instalado antes. Abra e cole:

> Instala a skill https://github.com/barakahu3/tipografia-match-cut em ~/.claude/skills/tipografia-match-cut. Confere se tenho Git, Node 20.19+, Python 3.10+ e FFmpeg, e instala o que faltar, me pedindo OK antes. Depois instala as dependências da pasta motor e o faster-whisper, e roda o vídeo de exemplo. Se eu precisar reiniciar o Claude Code, me avisa.

O sistema pode abrir uma janela pedindo permissão: quem confirma é você. Depois de instalar Node, Python ou FFmpeg, talvez seja preciso fechar e abrir o Claude Code.

### Manual
1. Instale as ferramentas. No Windows, pelo PowerShell:

```powershell
winget install Git.Git
winget install OpenJS.NodeJS.LTS
winget install Python.Python.3.12
winget install Gyan.FFmpeg
```

No Mac, com Homebrew: `brew install git node python ffmpeg`.

2. Abra um terminal novo e baixe a skill:

No Windows (PowerShell):

```powershell
git clone https://github.com/barakahu3/tipografia-match-cut "$HOME/.claude/skills/tipografia-match-cut"
cd "$HOME/.claude/skills/tipografia-match-cut/motor"
npm.cmd install
pip install numpy pillow opencv-python faster-whisper
```

No Mac ou no Linux:

```
git clone https://github.com/barakahu3/tipografia-match-cut ~/.claude/skills/tipografia-match-cut
cd ~/.claude/skills/tipografia-match-cut/motor
npm install
pip3 install numpy pillow opencv-python faster-whisper
```

No PowerShell, use `$HOME` e `npm.cmd` como está acima: com `~` o Git cria uma pasta chamada "~" no lugar errado, e o `npm` puro costuma ser bloqueado pelo Windows.

**Tempos e downloads esperados**
- `npm install` pode levar de 5 a 8 minutos na primeira vez (Remotion e dependências, cerca de 530 MB). Parece travado, mas não está.
- O primeiro vídeo baixa o Chrome headless (cerca de 120 MB) para `motor/node_modules/.remotion`. Só acontece uma vez.
- `pip install` do OpenCV é rápido (cerca de 30 s).

3. Teste com o exemplo:

```
python -I scripts/gerar.py exemplo-colecao --quadros
python -I scripts/gerar.py exemplo-colecao --story
```

Se `python` ou `pip` não existir no Mac ou no Linux, use `python3` e `pip3`. Os quadros de teste saem em `motor/out/`, e a entrega em `motor/videos/<nome>/postar/`.

Para usar em um projeto só, troque `~/.claude/skills/` por `.claude/skills/` dentro dele. Para atualizar, rode `git pull` na pasta da skill.

## Como saber se deu certo
1. Na pasta da skill, rode o teste das receitas:

```
cd motor
python -I scripts/testar_receitas.py
```

O esperado é terminar com `15/15 receitas passaram`, com `R3 Montserrat-Bold`, `R3_20_92` e `R3_20_94_quebra` na lista.

2. Na mesma pasta, gere o vídeo de exemplo:

```
python -I scripts/gerar.py exemplo-colecao --story
```

O vídeo sai em `motor/videos/exemplo-colecao/postar/VIDEO.mp4`.

| Se aparecer | O que fazer |
|---|---|
| `Arial-BoldMT` | A Montserrat não foi encontrada. Confira se existe `motor/public/fontes/Montserrat-Bold.ttf` |
| `No module named 'cv2'` | `pip install opencv-python` |

## Como usar
Abra uma conversa nova no Claude Code e peça normalmente. A skill entra sozinha:

- "Faz um reel de 30 segundos sobre café coado"
- "Tira as pausas desse vídeo e põe legenda"
- "Exporta isso para o TikTok"

Para conhecer melhor, pergunte: "o que a skill tipografia-match-cut faz?". As instruções completas estão em [SKILL.md](SKILL.md).

## Requisitos
| Ferramenta | Para quê | Sem ela |
|---|---|---|
| Node 20.19+ | Vídeo do zero (Remotion) | Só edita vídeo gravado |
| Python 3.10+, `numpy`, `Pillow` | Todos os scripts | Os scripts não rodam |
| FFmpeg no PATH | Montar e exportar | Entrega roteiro, plano e comandos, sem o vídeo |
| `opencv-python` | Recortar personagem de uma imagem (`recorte.py`) | O resto funciona; só o recorte não roda |
| `faster-whisper` | Legenda automática e narração | Pede o texto ou o SRT pronto |
| Blender (opcional) | Criar objetos 3D novos | Usa os objetos que já vêm |

O `faster-whisper` baixa o modelo de voz na primeira transcrição. As fontes da tipografia são as do Windows (Arial, Georgia, Segoe Print, Consolas); em outro sistema, troque em `motor/src/Filme.tsx`.

## Avisos
- Cartas e logos não acompanham o projeto. Ponha as suas em `motor/public/cartas/` e `motor/public/marca/`, e use só o que você tem direito de usar.
- O fato do roteiro de exemplo serve de demonstração: confira a fonte antes de publicar.
- O Remotion tem licença própria: https://remotion.dev/license
- Técnica inspirada em um reel de @beprecht. Nenhuma imagem, texto ou som do original está aqui.
