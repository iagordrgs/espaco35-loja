"""Uso: python ferramentas/recortar_vitrine.py "E35-014:espaco35-14.jpg,E35-001:espaco35-01.jpg"
(código do par : foto em public/imagens; acrescente :forte para pares de sola colorida ou :contato para sola branca ou prata). Confira a prova antes de publicar.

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


def recortar(origem: Path, forte: bool = False, contato: bool = False, vao_minimo: int = 60, coluna: bool = False, ancora: float = 0.0):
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
        for idx in np.where(areas > vao_minimo)[0] + 1:
            mancha = rot2 == idx
            anel = nd.binary_dilation(mancha, iterations=4) & ~mancha
            # vão de verdade é cercado pela borda do par (escura ou colorida); reflexo do metal é cercado de claro
            if dist[anel].mean() > 36:  # medido: vãos 37-90, reflexos de metal 15-33
                fundo |= mancha
    fundo = nd.binary_opening(fundo, iterations=1)
    if forte:
        # sombra cinza do estúdio sob a sola e no vão do arco: cinza sem cor, na metade de baixo do par, ligada ao fundo.
        # Só para pares de sola colorida (num tênis de sola branca isso apagaria a sola).
        linhas = np.where((~fundo).any(axis=1))[0]
        topo, base = linhas.min(), linhas.max()
        faixa_baixa = np.zeros_like(fundo)
        faixa_baixa[int(topo + 0.5 * (base - topo)):] = True
        cinza_baixo = (sat < 0.07) & (dist < 85) & faixa_baixa
        rot4, _ = nd.label(cinza_baixo | fundo)
        ligados = np.unique(rot4[fundo])
        fundo |= np.isin(rot4, ligados[ligados > 0]) & cinza_baixo

    # 3) faixa perto do fundo: transparência pelo quanto escurece o branco (sombra e borda suave)
    faixa = nd.binary_dilation(fundo, iterations=8) & ~fundo
    alfa = np.ones_like(dist)
    alfa[fundo] = 0
    cinza = faixa & (sat < 0.10)
    if forte:
        # sombra de contato do estúdio (tom levemente quente) logo abaixo da sola: vira sombra escura e transparente
        linhas = np.where((~fundo).any(axis=1))[0]
        topo, base = linhas.min(), linhas.max()
        faixa_baixa = np.zeros_like(fundo)
        faixa_baixa[int(topo + 0.6 * (base - topo)):] = True
        cinza |= nd.binary_dilation(fundo, iterations=22) & ~fundo & faixa_baixa & (sat < 0.25) & (dist < 70)
    alfa[cinza] = np.clip((dist[cinza] - 4) / 90, 0, 1)
    sombra_contato = np.zeros_like(fundo)
    if forte or contato:
        if not forte:  # modo contato: só a faixa de baixo, para pares de sola branca ou prata
            linhas = np.where((~fundo).any(axis=1))[0]
            topo, base = linhas.min(), linhas.max()
            faixa_baixa = np.zeros_like(fundo)
            faixa_baixa[int(topo + 0.6 * (base - topo)):] = True
        # sombra de contato cinza sob a sola (ligada ao fundo): vira sombra preta, transparente na medida em que
        # escurecia o branco do estúdio (em parede escura ela some no tom certo, sem faixa clara)
        # sola branca/prata: só o cinza mais escuro (a sombra), nunca o branco da sola
        cinza_sob = (sat < 0.06) & (dist >= (12 if forte else 55)) & faixa_baixa
        rot5, _ = nd.label(cinza_sob | fundo)
        ligados = np.unique(rot5[fundo])
        sombra_contato = np.isin(rot5, ligados[ligados > 0]) & cinza_sob
        alfa[sombra_contato] = np.clip(dist[sombra_contato] / 255 * 0.9, 0, 0.85)
    if coluna:
        # prata e sola branca: em cada coluna, abaixo do último ponto que é sapato de verdade (cor ou contorno escuro),
        # o cinza claro é sombra do estúdio
        linhas = np.where((~fundo).any(axis=1))[0]
        topo, base = linhas.min(), linhas.max()
        inicio = int(topo + 0.55 * (base - topo))
        firme = ((dist >= 75) | (sat >= 0.09)) & ~fundo
        for x in range(firme.shape[1]):
            ys = np.where(firme[inicio:, x])[0]
            comeco = inicio + (ys.max() + 2 if len(ys) else 0)  # coluna sem sapato embaixo: tudo ali é sombra
            abaixo = slice(comeco, None)
            col = ~fundo[abaixo, x] & (sat[abaixo, x] < 0.09) & (dist[abaixo, x] < 75)
            idx = np.where(col)[0] + comeco
            sombra_contato[idx, x] = True
            alfa[idx, x] = np.clip(dist[idx, x] / 255 * 0.9, 0, 0.6)
    if ancora:
        # âncora pela cor: em cada coluna, abaixo do último ponto que tem cor (sola caramelo, sola creme), o cinza
        # neutro é a sombra do chão do estúdio e sai inteiro (a sombra de verdade vem do site)
        linhas = np.where((~fundo).any(axis=1))[0]
        topo, base = linhas.min(), linhas.max()
        inicio = int(topo + 0.5 * (base - topo))
        tem_cor = (sat >= ancora) & (dist >= 20) & ~fundo
        for x in range(tem_cor.shape[1]):
            ys = np.where(tem_cor[inicio:, x])[0]
            comeco = inicio + (ys.max() + 1 if len(ys) else 0)
            neutro = ~fundo[comeco:, x] & (sat[comeco:, x] < ancora)
            idx = np.where(neutro)[0] + comeco
            alfa[idx, x] = 0
            fundo[idx, x] = True
    alfa = np.asarray(Image.fromarray((alfa * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32) / 255

    # cor: tira o branco misturado (a = alfa*C + (1-alfa)*255)
    cor = a.copy()
    mix = (alfa > 0.02) & (alfa < 0.99)
    for c in range(3):
        canal = cor[..., c]
        canal[mix] = np.clip((canal[mix] - (1 - alfa[mix]) * 255) / alfa[mix], 0, 255)
    # na sombra cinza, a cor vira um marrom-escuro (sombra quente, como na loja)
    sombra = (cinza & (alfa < 0.6)) | sombra_contato
    cor[sombra] = np.array([22, 16, 12], dtype=np.float32)

    out = Image.fromarray(np.dstack([cor, alfa * 255]).astype(np.uint8), "RGBA")
    out = nivelar(out.crop(out.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()))
    out.thumbnail((1000, 1000))
    return out


def nivelar(im: Image.Image) -> Image.Image:
    """Gira o par para o salto e a ponta ficarem na mesma linha: assim ele assenta na prateleira em vez de parecer
    apoiado só na ponta (as fotos de estúdio são tiradas de cima, com o salto mais alto que a ponta)."""
    a = np.array(im.getchannel("A")) > 128
    pontos = [(x, int(np.where(a[:, x])[0].max())) for x in range(a.shape[1]) if a[:, x].any()]
    casco = []  # contorno de baixo (casco convexo inferior)
    for p in pontos:
        while len(casco) >= 2:
            (x1, y1), (x2, y2) = casco[-2], casco[-1]
            if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) >= 0:
                casco.pop()
            else:
                break
        casco.append(p)
    # aresta de apoio: a mais longa do contorno de baixo (do salto até a frente da sola)
    (x1, y1), (x2, y2) = max(zip(casco, casco[1:]), key=lambda e: e[1][0] - e[0][0])
    girado = im.rotate(np.degrees(np.arctan2(y2 - y1, x2 - x1)), resample=Image.BICUBIC, expand=True)
    return girado.crop(girado.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())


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
    # código:foto  ou  código:foto:forte  (modo forte = tira a sombra cinza sob a sola; só para sola colorida)
    codigo, arquivo, *modo = par.split(":")
    out = recortar(R / "public" / "imagens" / arquivo, forte="forte" in modo, contato="contato" in modo, vao_minimo=250 if "metal" in modo else 60, coluna="coluna" in modo,
                  ancora=next((int(m[6:]) / 100 for m in modo if m.startswith("ancora")), 0.0))
    destino = SAIDA / f"{codigo.lower()}.webp"
    out.save(destino, "WEBP", quality=86, method=6)
    imgs.append(out)
    print(codigo, out.size, round(destino.stat().st_size / 1024), "KB")
prova(imgs, (26, 19, 15), "prova-escuro.jpg")
prova(imgs, (236, 228, 218), "prova-claro.jpg")
print("provas em", TMP / "prova-escuro.jpg", "e", TMP / "prova-claro.jpg")
