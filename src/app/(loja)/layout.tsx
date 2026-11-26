import { CartProvider } from "@/context/CartContext";
import { EstoqueProvider } from "@/context/EstoqueContext";
import { FavoritesProvider } from "@/context/FavoritesContext";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import WhatsAppFloat from "@/components/WhatsAppFloat";
import MarcaHidratacao from "@/components/MarcaHidratacao";
import SacolaAviso from "@/components/SacolaAviso";
import { getEstoque } from "@/lib/estoque";
import "./tema-loja.css";
import "./parede-vitrine.css";

export default async function LojaLayout({ children }: { children: React.ReactNode }) {
  // situação de cada par (vendido/reservado) vinda do painel; vai para o carrinho no celular da cliente
  const estoque = await getEstoque();

  return (
    <EstoqueProvider estoque={estoque}>
      <CartProvider>
        <FavoritesProvider>
          {/* .loja liga o tema da loja (preto, marfim e dourado da logo); o painel da equipe fica com o tema dele */}
          <div className="loja">
            <Header />
            <main className="flex-1">{children}</main>
            <Footer />
            <WhatsAppFloat />
            <SacolaAviso />
          </div>
          <MarcaHidratacao />
        </FavoritesProvider>
      </CartProvider>
    </EstoqueProvider>
  );
}
