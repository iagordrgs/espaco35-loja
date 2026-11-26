"use client";

import Image from "next/image";
import Link from "next/link";
import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import { useCart } from "@/context/CartContext";
import { formatPrice, type Product } from "@/data/products";
import { fotoVitrine } from "@/data/vitrine";

// Vitrine da página inicial, no modelo do site de referência (reel): uma parede de reboco iluminada com os pares em
// prateleiras de acrílico. Passar o mouse acende a prateleira; tocar num par faz a "câmera" entrar na parede até ele
// (computador) ou o par crescer até a tela cheia (celular), com nome, preço e compra ao lado.

type Par = Pick<Product, "slug" | "code" | "name" | "brand" | "category" | "price" | "compareAtPrice" | "colors" | "description" | "soldOut" | "reserved">;

const CATEGORIA: Record<string, string> = { sandalias: "Sandália", sapatos: "Sapato", tenis: "Tênis", botas: "Bota" };
const ZOOM = 2.45; // quanto a câmera aproxima no computador
const MOBILE = "(max-width: 900px)";

export default function ParedeVitrine({ pares }: { pares: Par[] }) {
  const [ativo, setAtivo] = useState<number | null>(null);
  const [camera, setCamera] = useState<{ x: number; y: number; s: number }>({ x: 0, y: 0, s: 1 });
  const [movendo, setMovendo] = useState(0); // muda a cada movimento: reinicia o borrão de movimento
  const [celular, setCelular] = useState(false);
  const cenaRef = useRef<HTMLDivElement>(null);
  const parRefs = useRef<(HTMLButtonElement | null)[]>([]);
  const { add, has } = useCart();

  useEffect(() => {
    const m = window.matchMedia(MOBILE);
    const atualiza = () => setCelular(m.matches);
    atualiza();
    m.addEventListener("change", atualiza);
    return () => m.removeEventListener("change", atualiza);
  }, []);

  // câmera: leva o par escolhido para o centro da tela, aumentado
  const enquadrar = useCallback((i: number | null) => {
    const cena = cenaRef.current;
    const alvo = i == null ? null : parRefs.current[i];
    if (!cena || !alvo || celular) {
      setCamera({ x: 0, y: 0, s: 1 });
      return;
    }
    // posição do par na parede sem zoom: desfaz a transformação que a câmera tem AGORA (pode estar no meio do caminho)
    const secao = (cena.parentElement ?? cena).getBoundingClientRect();
    const m = new DOMMatrixReadOnly(getComputedStyle(cena).transform === "none" ? undefined : getComputedStyle(cena).transform);
    const r = alvo.getBoundingClientRect();
    const cx = (r.left + r.width / 2 - secao.left - m.e) / m.a;
    const cy = (r.top + r.height * 0.5 - secao.top - m.f) / m.d;
    setCamera({ s: ZOOM, x: secao.width * 0.5 - cx * ZOOM, y: secao.height * 0.43 - cy * ZOOM });
  }, [celular]);

  const abrir = useCallback((i: number) => {
    setAtivo(i);
    setMovendo((n) => n + 1);
  }, []);
  const fechar = useCallback(() => {
    setAtivo(null);
    setMovendo((n) => n + 1);
  }, []);
  const passar = useCallback((d: number) => {
    setAtivo((atual) => (atual == null ? atual : (atual + d + pares.length) % pares.length));
    setMovendo((n) => n + 1);
  }, [pares.length]);

  useLayoutEffect(() => {
    enquadrar(ativo);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ativo, celular]);

  // borrão de movimento: reinicia a animação a cada movimento da câmera
  useEffect(() => {
    const el = cenaRef.current;
    if (!el || !movendo) return;
    el.classList.remove("is-movendo");
    void el.offsetWidth;
    el.classList.add("is-movendo");
  }, [movendo]);

  // celular: o par aberto ocupa a tela; a página por trás não rola
  useEffect(() => {
    if (ativo == null || !celular) return;
    const antes = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => { document.body.style.overflow = antes; };
  }, [ativo, celular]);

  useEffect(() => {
    if (ativo == null) return;
    const tecla = (e: KeyboardEvent) => {
      if (e.key === "Escape") fechar();
      if (e.key === "ArrowRight") passar(1);
      if (e.key === "ArrowLeft") passar(-1);
    };
    const redimensiona = () => enquadrar(ativo);
    window.addEventListener("keydown", tecla);
    window.addEventListener("resize", redimensiona);
    return () => {
      window.removeEventListener("keydown", tecla);
      window.removeEventListener("resize", redimensiona);
    };
  }, [ativo, fechar, passar, enquadrar]);

  const par = ativo == null ? null : pares[ativo];
  const disponivel = par ? !par.soldOut && !par.reserved : false;

  return (
    <section className={`parede${ativo != null ? " is-aberta" : ""}`} aria-label="Vitrine Espaço 35">
      <div
        ref={cenaRef}
        className="parede-camera"
        style={{ transform: `translate3d(${camera.x}px, ${camera.y}px, 0) scale(${camera.s})` }}
      >
        <div className="parede-reboco" aria-hidden="true" />
        <ul className="parede-grade">
          {pares.map((p, i) => (
            <li key={p.slug} className={`parede-nicho${ativo === i ? " is-ativo" : ""}${p.soldOut ? " is-vendido" : ""}`}>
              <button
                ref={(el) => { parRefs.current[i] = el; }}
                type="button"
                className="parede-par"
                onClick={() => (ativo === i ? fechar() : abrir(i))}
                aria-label={`${p.name}, ${formatPrice(p.price)}${p.soldOut ? ", vendido" : p.reserved ? ", reservado" : ""}`}
                tabIndex={ativo != null && ativo !== i ? -1 : 0}
              >
                <span className="parede-foto">
                  <Image src={fotoVitrine(p.code)} alt="" fill sizes="(max-width: 900px) 50vw, 50vw" quality={90} priority />
                </span>
                <span className="parede-prateleira" aria-hidden="true"><span className="parede-acrilico" /></span>
                <span className="parede-etiqueta" aria-hidden="true">
                  <span>{p.name}</span>
                  <span>{p.soldOut ? "Vendido" : p.reserved ? "Reservado" : formatPrice(p.price)}</span>
                </span>
              </button>
            </li>
          ))}
        </ul>
      </div>

      {/* textos da parede (somem quando um par está aberto) */}
      <div className="parede-abertura" aria-hidden={ativo != null}>
        <p className="parede-kicker">Espaço 35 · Coleção Nº1</p>
        <h1 className="parede-titulo">Cada par, um só.</h1>
        <p className="parede-sub">Toque em um par para ver de perto.</p>
      </div>
      <div className="parede-rodape" aria-hidden={ativo != null}>
        <span>Tamanho 35 · par único · Fortaleza</span>
        <Link href="/produtos">Ver toda a coleção <span aria-hidden="true">→</span></Link>
      </div>

      {/* o par aberto */}
      {par && (
        <div className={`parede-detalhe${celular ? " is-celular" : ""}`} role="dialog" aria-modal="false" aria-label={par.name}>
          {celular && (
            <div className="parede-detalhe-palco" aria-hidden="true">
              <span className="parede-foto parede-foto-grande">
                <Image src={fotoVitrine(par.code)} alt="" fill sizes="100vw" quality={90} />
              </span>
              <span className="parede-prateleira is-acesa"><span className="parede-acrilico" /></span>
            </div>
          )}
          <div className="parede-detalhe-titulo">
            <p className="parede-kicker">{String(ativo! + 1).padStart(2, "0")} · {CATEGORIA[par.category] ?? "Par"} · {par.brand}</p>
            <h2>{par.name}</h2>
            <p className="parede-detalhe-texto">{par.description}</p>
          </div>
          <div className="parede-detalhe-compra">
            <div className="parede-detalhe-preco">
              {par.compareAtPrice != null && <s>{formatPrice(par.compareAtPrice)}</s>}
              <strong>{formatPrice(par.price)}</strong>
            </div>
            <dl className="parede-detalhe-ficha">
              <div><dt>Tamanho</dt><dd>35 · par único</dd></div>
              <div><dt>Cor</dt><dd>{par.colors.join(", ")}</dd></div>
              <div><dt>Código</dt><dd>{par.code}</dd></div>
            </dl>
            {disponivel ? (
              has(par.slug) ? (
                <Link href="/carrinho" className="parede-botao">Na sacola · finalizar <span aria-hidden="true">→</span></Link>
              ) : (
                <button type="button" className="parede-botao" onClick={() => add(par.slug)}>Adicionar à sacola</button>
              )
            ) : (
              <span className="parede-botao is-indisponivel">{par.soldOut ? "Vendido" : "Reservado"}</span>
            )}
            <Link href={`/produtos/${par.slug}`} className="parede-link">Ver todas as fotos <span aria-hidden="true">→</span></Link>
          </div>
          <div className="parede-detalhe-nav">
            <button type="button" className="parede-link" onClick={fechar}><span aria-hidden="true">←</span> Voltar para a vitrine</button>
            <div className="parede-paginas">
              <button type="button" onClick={() => passar(-1)} aria-label="Par anterior">‹</button>
              <span>{String(ativo! + 1).padStart(2, "0")} / {String(pares.length).padStart(2, "0")}</span>
              <button type="button" onClick={() => passar(1)} aria-label="Próximo par">›</button>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
