import Image from "next/image";
import Link from "next/link";
import { ViewTransition } from "react";
import { formatPrice, type Product } from "@/data/products";
import { VITRINE, fotoVitrine, transicaoPar } from "@/data/vitrine";

// Vitrine da página inicial: parede escura com nichos iluminados, um par por prateleira de vidro.
// Ao tocar no par, ele "cresce" até a página dele (transição de visualização do navegador).
export default function Vitrine({ catalogo }: { catalogo: Product[] }) {
  const pares = VITRINE.map((codigo) => catalogo.find((p) => p.code === codigo)).filter((p): p is Product => Boolean(p));

  return (
    <section className="vitrine" aria-labelledby="vitrine-titulo">
      <div className="vitrine-topo">
        <span className="eyebrow">Vitrine Espaço 35</span>
        <h1 id="vitrine-titulo">
          Cada par, <em>um só.</em>
        </h1>
        <p>Calçados femininos novos e originais, escolhidos a dedo no número 35. Toque em um par para ver de perto.</p>
      </div>

      <ul className="vitrine-parede">
        {pares.map((par, i) => (
          <li key={par.slug} className={`vitrine-nicho${par.soldOut ? " is-vendido" : ""}`} style={{ "--atraso": `${i * 70}ms` } as React.CSSProperties}>
            <Link href={`/produtos/${par.slug}`} className="vitrine-link" aria-label={`${par.name}, ${formatPrice(par.price)}`}>
              <span className="vitrine-luz" aria-hidden="true" />
              <ViewTransition name={transicaoPar(par.slug)} share="morph" default="none">
                <span className="vitrine-par">
                  <Image src={fotoVitrine(par.code)} alt={par.name} fill sizes="(max-width: 720px) 44vw, 18vw" priority={i < 4} />
                </span>
              </ViewTransition>
              <span className="vitrine-prateleira" aria-hidden="true" />
              {(par.soldOut || par.reserved) && <span className="vitrine-etiqueta">{par.soldOut ? "Vendido" : "Reservado"}</span>}
              <span className="vitrine-legenda">
                <span className="vitrine-nome">{par.name}</span>
                <span className="vitrine-preco">{formatPrice(par.price)}</span>
              </span>
            </Link>
          </li>
        ))}
      </ul>

      <div className="vitrine-rodape">
        <Link href="/produtos" className="button button-ouro">Ver toda a coleção <span aria-hidden="true">↗</span></Link>
        <span>Tamanho 35 · par único · enviamos para todo o Brasil</span>
      </div>
    </section>
  );
}
