"""Uso: python ferramentas/recortar_vitrine.py "E35-014:espaco35-14.jpg,E35-001:espaco35-01.jpg"
(código do par : foto em public/imagens). Confira a prova antes de publicar.

Recorta pares fotografados em fundo branco e salva WebP com transparência em public/vitrine/<codigo>.webp.
1) fundo = branco ligado à borda da foto; 2) vãos fechados (entre tiras, sob o salto) = manchas de branco quase
puro; 3) faixa da borda e sombra cinza = transparência proporcional ao quanto escurece o branco, em tom escuro
(vira sombra de verdade no fundo escuro, sem auréola clara). Gera uma prova sobre fundo escuro e outra sobre claro."""
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd

sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parent.parent
SAIDA = R / "public" / "vitrine"
TMP = Path(tempfile.gettempdir())  # provas: prova-escuro.jpg e prova-claro.jpg
SAIDA.mkdir(parents=True, exist_ok=True)


def recortar(origem: Path):
    a = np.asarray(Image.open(origem).convert("RGB")).astype(np.float32)
    mx, mn = a.max(axis=2), a.min(axis=2)
    dist = 255 - mn  # 0 = branco puro
    sat = (mx - mn) / np.maximum(mx, 1)

    # 1) branco ligado à borda
    perto = dist < 26
    rot, _ = nd.label(perto)
    borda = np.unique(np.concatenate([rot[0], rot[-1], rot[:, 0], rot[:, -1]]))
    fundo = np.isin(rot, borda[borda > 0])
    # 2) vãos fechados: manchas de branco quase puro, sem cor, com tamanho de vão
    puro = (dist < 7) & (sat < 0.03)
    rot2, n2 = nd.label(puro)
    if n2:
        areas = nd.sum(np.ones_like(dist), rot2, index=np.arange(1, n2 + 1))
        for idx in np.where(areas > 250)[0] + 1:
            mancha = rot2 == idx
            anel = nd.binary_dilation(mancha, iterations=4) & ~mancha
            # vão de verdade é cercado pela borda do par (escura ou colorida); reflexo do metal é cercado de claro
            if dist[anel].mean() > 36:  # medido: vãos 37-90, reflexos de metal 15-33
                fundo |= mancha
    fundo = nd.binary_opening(fundo, iterations=1)

    # 3) faixa perto do fundo: transparência pelo quanto escurece o branco (sombra e borda suave)
    faixa = nd.binary_dilation(fundo, iterations=8) & ~fundo
    alfa = np.ones_like(dist)
    alfa[fundo] = 0
    cinza = faixa & (sat < 0.10)
    alfa[cinza] = np.clip((dist[cinza] - 4) / 90, 0, 1)
    alfa = np.asarray(Image.fromarray((alfa * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32) / 255

    # cor: tira o branco misturado (a = alfa*C + (1-alfa)*255)
    cor = a.copy()
    mix = (alfa > 0.02) & (alfa < 0.99)
    for c in range(3):
        canal = cor[..., c]
        canal[mix] = np.clip((canal[mix] - (1 - alfa[mix]) * 255) / alfa[mix], 0, 255)
    # na sombra cinza, a cor vira um marrom-escuro (sombra quente, como na loja)
    sombra = cinza & (alfa < 0.6)
    cor[sombra] = np.array([30, 20, 14], dtype=np.float32)

    out = Image.fromarray(np.dstack([cor, alfa * 255]).astype(np.uint8), "RGBA")
    out = out.crop(out.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
    out.thumbnail((1000, 1000))
    return out


def prova(imgs, fundo_rgb, nome):
    cols = 5
    tiles = []
    for im in imgs:
        t = Image.new("RGB", (520, 360), fundo_rgb)
        x = im.copy()
        x.thumbnail((460, 300))
        t.paste(x, ((520 - x.width) // 2, 340 - x.height), x)
        tiles.append(t)
    folha = Image.new("RGB", (cols * 520, ((len(tiles) + cols - 1) // cols) * 360))
    for i, t in enumerate(tiles):
        folha.paste(t, ((i % cols) * 520, (i // cols) * 360))
    folha.save(TMP / nome, quality=85)


imgs = []
for par in sys.argv[1].split(","):
    codigo, arquivo = par.split(":")
    out = recortar(R / "public" / "imagens" / arquivo)
    destino = SAIDA / f"{codigo.lower()}.webp"
    out.save(destino, "WEBP", quality=86, method=6)
    imgs.append(out)
    print(codigo, out.size, round(destino.stat().st_size / 1024), "KB")
prova(imgs, (26, 19, 15), "prova-escuro.jpg")
prova(imgs, (236, 228, 218), "prova-claro.jpg")
print("provas em", TMP / "prova-escuro.jpg", "e", TMP / "prova-claro.jpg")
