"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { clientApi } from "@/lib/api";
import type { Cart } from "@/lib/types";

const ITEMS = [
  { href: "/", label: "Главная" },
  { href: "/catalog", label: "Каталог" },
  { href: "/search", label: "Поиск" },
  { href: "/favorites", label: "Избранное" },
  { href: "/cart", label: "Корзина" },
];

export function MobileBar() {
  const pathname = usePathname();
  const [count, setCount] = useState(0);

  useEffect(() => {
    const refresh = () => {
      clientApi<Cart>("/cart/")
        .then((cart) => setCount(cart.items_count))
        .catch(() => setCount(0));
    };
    refresh();
    window.addEventListener("sitiy-cart", refresh);
    return () => window.removeEventListener("sitiy-cart", refresh);
  }, [pathname]);

  return (
    <nav className="fixed inset-x-0 bottom-0 z-40 border-t border-[var(--line)] bg-[rgba(255,250,243,.96)] px-2 py-2 backdrop-blur md:hidden" aria-label="Мобильное меню">
      <div className="flex gap-1 text-center text-[11px] min-[360px]:text-xs">
        {ITEMS.map((item) => {
          const active = item.href === "/" ? pathname === "/" : pathname.startsWith(item.href);
          return (
            <Link key={item.href} href={item.href} className={`grid min-w-0 flex-auto place-content-center rounded-xl px-0.5 py-2 [overflow-wrap:anywhere] ${active ? "bg-[var(--paper)] font-semibold text-[var(--burgundy)]" : ""}`}>
              {item.label}
              {item.href === "/cart" && count ? ` · ${count}` : ""}
            </Link>
          );
        })}
      </div>
    </nav>
  );
}
