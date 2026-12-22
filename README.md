# Edição de vídeo e tipografia com corte casado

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

## Requisitos
Node 20.19+, Python 3.10+ com `numpy` e `Pillow`, e `ffmpeg` no PATH. Blender só para criar objetos novos. As fontes são as do Windows (Arial, Georgia, Segoe Print, Consolas); em outro sistema, troque em `motor/src/Filme.tsx`.

## Instalação
Copie esta pasta para `.claude/skills/tipografia-match-cut/` do seu projeto e rode:

```
cd motor
npm install
pip install numpy pillow
python -I scripts/gerar.py exemplo-colecao --quadros
python -I scripts/gerar.py exemplo-colecao --story
```

Os quadros de teste saem em `motor/out/`, e a entrega em `motor/videos/<nome>/postar/`. Instruções completas em [SKILL.md](SKILL.md).

## Avisos
- Cartas e logos não acompanham o projeto. Ponha as suas em `motor/public/cartas/` e `motor/public/marca/`, e use só o que você tem direito de usar.
- O fato do roteiro de exemplo serve de demonstração: confira a fonte antes de publicar.
- O Remotion tem licença própria: https://remotion.dev/license
- Técnica inspirada em um reel de @beprecht. Nenhuma imagem, texto ou som do original está aqui.
