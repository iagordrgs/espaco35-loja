"""Gera a textura de parede de reboco da vitrine (public/vitrine/parede.jpg).
Relevo de várias escalas (ruído suavizado) iluminado por uma luz vinda de cima à esquerda, como uma parede
de verdade fotografada. A luz geral (mais clara em cima à esquerda, mais escura nos cantos) fica no CSS.
Uso: python ferramentas/gerar_parede.py   (opcional: largura altura semente)"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

R = Path(__file__).resolve().parent.parent
L = int(sys.argv[1]) if len(sys.argv) > 1 else 3200
A = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 35)

# relevo: soma de ruídos em escalas diferentes (poros finos, ondulação da massa, manchas largas)
altura = np.zeros((A, L), np.float32)
for sigma, peso in ((0.8, .25), (2, .35), (6, .5), (18, .9), (60, 1.4), (180, 2.0)):
    camada = gaussian_filter(rng.standard_normal((A, L)).astype(np.float32), sigma)
    altura += peso * camada / (camada.std() + 1e-6)
# marcas de desempenadeira: arrastos alongados na diagonal, bem leves
arrasto = gaussian_filter(rng.standard_normal((A, L)).astype(np.float32), (3, 22))
altura += .25 * arrasto / (arrasto.std() + 1e-6)

# iluminação: normal da superfície contra uma luz de cima à esquerda, rasante (realça o relevo)
gy, gx = np.gradient(altura)
forca = 0.35  # reboco liso e fosco: relevo discreto
nx, ny, nz = -gx * forca, -gy * forca, np.ones_like(altura)
norma = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
luz = np.array([-0.55, -0.62, 0.56])
luz = luz / np.linalg.norm(luz)
sombra = (nx * luz[0] + ny * luz[1] + nz * luz[2]) / norma
sombra = np.clip(sombra, 0, 1)

# variação de tom da massa (manchas largas, quase imperceptíveis)
mancha = gaussian_filter(rng.standard_normal((A, L)).astype(np.float32), 220)
mancha = mancha / (np.abs(mancha).max() + 1e-6)

base = np.array([0.43, 0.40, 0.405])  # cinza com um fundo malva/quente, como no vídeo
tom = (0.78 + 0.32 * sombra)[..., None] * base[None, None, :] * (1 + 0.09 * mancha[..., None])
tom += rng.normal(0, 0.006, tom.shape)  # grão de sensor
img = np.clip(tom * 255, 0, 255).astype(np.uint8)
destino = R / "public" / "vitrine" / "parede.jpg"
Image.fromarray(img).save(destino, quality=80, optimize=True, progressive=True)
print(destino, img.shape, round(destino.stat().st_size / 1024), "KB")
