# Como recortar os pares da vitrine

Rodar da pasta do projeto, um ou vários pares de uma vez (código : foto em public/imagens : modo):

    python ferramentas/recortar_vitrine.py "E35-014:espaco35-14.jpg:forte,E35-001:espaco35-01.jpg"

Modo de cada par (conferir a prova que o programa indica antes de publicar):

- `forte`: sola colorida (caramelo, nude, dourado, marrom). Tira a sombra cinza do estúdio e o vão sob o arco.
- `contato`: sola branca lisa (ex.: E35-062). Só a sombra mais escura vira sombra.
- `metal` (junto com outro modo, ex. `:forte:metal`): par com enfeite prateado pequeno; só tira vãos grandes, para o brilho do metal não virar furo.
- `coluna`: prata, metálico claro e tênis com sola em degradê (ex.: E35-001, E35-017): a sombra é tratada coluna por coluna, só abaixo do sapato.

Usados em 2026-11-26: forte em E35-014, 004, 027, 009, 016, 012, 041; forte com metal em E35-055;  ancora12 em E35-001; contato e ancora4 em E35-062. O E35-017 (sola branca em degradê) não recortou bem e saiu da vitrine.

## Par assentado na prateleira

As fotos de estúdio são tiradas de cima, com o salto mais alto que a ponta. A ferramenta gira cada par até o salto e a frente da sola ficarem na mesma linha (função `nivelar`), para o par assentar no tampo da prateleira em vez de parecer apoiado só na ponta. Não precisa de modo: vale para todos.
