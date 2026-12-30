import Link from "next/link";
import { BrandLogo } from "@/components/BrandLogo";
import { serverGet } from "@/lib/api";
import { phoneHref } from "@/lib/format";
import type { HomeContent } from "@/lib/types";

type PageLink = { title: string; slug: string; show_in_footer: boolean };

export async function Footer() {
  let pages: PageLink[] = [];
  let home: HomeContent | null = null;
  try {
    [pages, home] = await Promise.all([
      serverGet<PageLink[]>("/api/v1/content/pages/"),
      serverGet<HomeContent>("/api/v1/content/home/"),
    ]);
  } catch {
    pages = [];
  }

  const footerLinks = home?.menu.filter((item) => item.location === "footer") || [];

  return (
    <footer className="mt-auto border-t border-[var(--line)] bg-[#efe4d3]">
      <div className="shell grid gap-8 py-12 md:grid-cols-3">
        <div>
          <div className="display text-3xl">{home?.site.name || "СЫТЫЙ"}</div>
          <p className="mt-3 max-w-sm text-[var(--muted)]">
            {home?.site.footer_text || home?.site.about_short}
          </p>
        </div>
        <div>
          <div className="mb-3 font-semibold">Адреса</div>
          {(home?.pickup_points || []).map((point) => (
            <p key={point.address}>{point.address.replace(/^Владивосток,\s*/i, "")}</p>
          ))}
          {home?.shop.phone && (
            <p className="mt-3">
              <a href={phoneHref(home.shop.phone)}>{home.shop.phone}</a>
            </p>
          )}
        </div>
        <div className="grid gap-2">
          <div className="mb-1 font-semibold">Документы</div>
          {pages.filter((page) => page.show_in_footer).map((page) => (
            <Link key={page.slug} href={`/pages/${page.slug}`}>
              {page.title}
            </Link>
          ))}
          {footerLinks.map((item) => (
            <Link key={item.id} href={item.url}>
              {item.label}
            </Link>
          ))}
        </div>
      </div>
    </footer>
  );
}
