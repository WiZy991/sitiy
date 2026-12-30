import type { Metadata } from "next";
import { Manrope, Unbounded } from "next/font/google";
import { CookieBanner } from "@/components/CookieBanner";
import { Footer } from "@/components/Footer";
import { Header } from "@/components/Header";
import { MobileBar } from "@/components/MobileBar";
import { ToastHost } from "@/components/ToastHost";
import { serverGet } from "@/lib/api";
import type { HomeContent } from "@/lib/types";
import "./globals.css";

const manrope = Manrope({
  subsets: ["latin", "cyrillic"],
  variable: "--font-manrope",
});

const unbounded = Unbounded({
  subsets: ["latin", "cyrillic"],
  variable: "--font-unbounded",
});

export async function generateMetadata(): Promise<Metadata> {
  try {
    const home = await serverGet<HomeContent>("/api/v1/content/home/");
    return {
      title: {
        default: home.site.seo_title,
        template: `%s · ${home.site.name}`,
      },
      description: home.site.seo_description,
    };
  } catch {
    return {
      title: {
        default: "СЫТЫЙ — доставка домашней еды во Владивостоке",
        template: "%s · СЫТЫЙ",
      },
      description:
        "Гастромаркет СЫТЫЙ: готовые блюда, полуфабрикаты ручной лепки, пироги и выпечка с доставкой по Владивостоку.",
    };
  }
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ru" className={`${manrope.variable} ${unbounded.variable}`} data-scroll-behavior="smooth">
      <body>
        <Header />
        <main>{children}</main>
        <Footer />
        <MobileBar />
        <CookieBanner />
        <ToastHost />
      </body>
    </html>
  );
}
