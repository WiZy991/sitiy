"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { mediaUrl } from "@/lib/format";

export type CarouselSlide = {
  id: number;
  title: string;
  kicker: string;
  subtitle: string;
  image: string;
  link: string;
  button_text: string;
  theme: "light" | "dark" | string;
  bg_color: string;
};

export function HeroCarousel({
  slides,
  autoplay = true,
  interval = 5,
}: {
  slides: CarouselSlide[];
  autoplay?: boolean;
  interval?: number;
}) {
  const [index, setIndex] = useState(0);
  const [paused, setPaused] = useState(false);
  const count = slides.length;
  const current = slides[index];

  useEffect(() => {
    if (!autoplay || paused || count < 2) return;
    const ms = Math.max(2, interval) * 1000;
    const timer = window.setInterval(() => setIndex((value) => (value + 1) % count), ms);
    return () => window.clearInterval(timer);
  }, [autoplay, paused, count, interval]);

  if (!current) return null;

  const darkText = current.theme === "dark";
  const go = (next: number) => setIndex((next + count) % count);

  return (
    <section
      className="hero-carousel"
      aria-roledescription="карусель"
      aria-label="Предложения магазина"
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
    >
      {slides.map((slide, slideIndex) => (
        <div
          key={slide.id}
          className={`hero-slide ${slideIndex === index ? "is-active" : ""}`}
          style={{
            backgroundColor: slide.bg_color || "#8c2b28",
            backgroundImage: slide.image ? `url("${mediaUrl(slide.image)}")` : undefined,
          }}
          aria-hidden={slideIndex !== index}
        >
          {slide.image && (
            // eslint-disable-next-line @next/next/no-img-element
            <img src={mediaUrl(slide.image)} alt="" className="hero-slide-image" />
          )}
          <div className={`hero-slide-copy ${darkText ? "is-dark" : ""}`}>
            {slide.kicker && <div className="hero-kicker text-sm uppercase tracking-[0.2em]">{slide.kicker}</div>}
            <h2 className="display mt-4 text-4xl md:text-6xl">{slide.title}</h2>
            {slide.subtitle && <p className="mt-4 max-w-xl text-lg">{slide.subtitle}</p>}
            <Link href={slide.link || "/catalog"} className={`btn mt-8 w-fit ${darkText ? "" : "gold"}`}>
              {slide.button_text || "Смотреть"}
            </Link>
          </div>
        </div>
      ))}
      {count > 1 && (
        <>
          <button className="hero-nav prev" type="button" aria-label="Предыдущий слайд" onClick={() => go(index - 1)}>
            ‹
          </button>
          <button className="hero-nav next" type="button" aria-label="Следующий слайд" onClick={() => go(index + 1)}>
            ›
          </button>
          <div className="hero-dots" role="tablist" aria-label="Слайды">
            {slides.map((slide, slideIndex) => (
              <button
                key={slide.id}
                type="button"
                role="tab"
                aria-selected={slideIndex === index}
                aria-label={`Слайд ${slideIndex + 1}: ${slide.title}`}
                className={slideIndex === index ? "is-active" : ""}
                onClick={() => setIndex(slideIndex)}
              />
            ))}
          </div>
        </>
      )}
    </section>
  );
}
