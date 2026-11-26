/*
 * ─────────────────────────────────────────────────────────────
 *  VITRINE DA PÁGINA INICIAL: os 10 pares expostos nas prateleiras
 *  Para trocar um par: troque o código aqui e ponha a foto recortada
 *  (fundo transparente) em public/vitrine/<código em minúsculas>.webp.
 *  A ordem da lista é a ordem nas prateleiras (da esquerda para a
 *  direita, de cima para baixo). Par vendido continua na prateleira
 *  com a etiqueta "Vendido" até ser trocado.
 * ─────────────────────────────────────────────────────────────
 */
export const VITRINE: string[] = [
  "E35-014",
  "E35-001",
  "E35-017",
  "E35-027",
  "E35-055",
  "E35-009",
  "E35-062",
  "E35-016",
  "E35-012",
  "E35-041",
];

export const fotoVitrine = (codigo: string) => `/vitrine/${codigo.toLowerCase()}.webp`;

// nome da transição que leva o par da prateleira até a página dele
export const transicaoPar = (slug: string) => `par-${slug}`;
