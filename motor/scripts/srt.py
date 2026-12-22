"""Áudio ou vídeo -> SRT com 1 a 3 palavras por bloco, em português. Uso: python -I srt.py ENTRADA SAIDA.srt [--max 3] [--modelo small]
Usa o faster-whisper já instalado. Só escreve o que ouviu; leia e corrija antes de queimar. Palavras com confiança abaixo de 0,6 saem na tela para revisão."""
import sys
sys.stdout.reconfigure(encoding="utf-8"); A = sys.argv; op = lambda n, d: A[A.index(n) + 1] if n in A else d
from faster_whisper import WhisperModel
M = int(op("--max", 3)); m = WhisperModel(op("--modelo", "small"), device="cpu", compute_type="int8"); segs, _ = m.transcribe(A[1], language="pt", word_timestamps=True, vad_filter=True)
W = [w for s in segs for w in (s.words or [])]
if not W: sys.exit("nenhuma fala encontrada: não gere legenda")
B, b = [], []
for w in W:
    if b and (len(b) >= M or w.start - b[-1].end > .35 or b[-1].word.strip()[-1] in ".,!?;:" or len("".join(x.word for x in b) + w.word) > 20): B.append(b); b = []
    b.append(w)
B.append(b); h = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t % 3600 // 60, t % 60, round(t % 1 * 1000) % 1000)
with open(A[2], "w", encoding="utf-8") as f:
    for i, b in enumerate(B): fim = max(b[-1].end, b[0].start + .2); fim = min(fim, B[i + 1][0].start) if i + 1 < len(B) else fim; f.write(f"{i + 1}\n{h(b[0].start)} --> {h(fim)}\n{''.join(x.word for x in b).strip()}\n\n")
print(f"{len(W)} palavras, {len(B)} blocos"); d = [f"{w.word.strip()} ({w.start:.1f}s)" for w in W if w.probability < .6]; print("revisar:", ", ".join(d) if d else "nenhuma com baixa confiança (leia tudo mesmo assim)")
