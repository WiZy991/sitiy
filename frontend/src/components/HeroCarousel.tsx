"use client";

import Link from "next/link";
import { useEffect, useMemo, useRef, useState } from "react";
import LiquidDrag, { type LiquidDragHandle, type LiquidDragItem } from "@/components/LiquidDrag";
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
  const dragRef = useRef<LiquidDragHandle>(null);
  const [index, setIndex] = useState(0);
  const [settled, setSettled] = useState(0);
  const [paused, setPaused] = useState(false);
  const [fontFamily, setFontFamily] = useState("Unbounded, sans-serif");
  const count = slides.length;
  const current = slides[settled] ?? slides[0];

  const items = useMemo<LiquidDragItem[]>(
    () =>
      slides.map((slide) => ({
        title: slide.title,
        image: mediaUrl(slide.image),
        background: slide.bg_color || "#8c2b28",
        color: slide.theme === "dark" ? "#241812" : "#fffaf3",
        imageScale: 1.18,
        alt: slide.subtitle || slide.title,
      })),
    [slides],
  );

  useEffect(() => {
    const probe = document.createElement("span");
    probe.className = "display";
    probe.style.position = "absolute";
    probe.style.visibility = "hidden";
    document.body.appendChild(probe);
    setFontFamily(getComputedStyle(probe).fontFamily || "Unbounded, sans-serif");
    probe.remove();
  }, []);

  useEffect(() => {
    if (!autoplay || paused || count < 2) return;
    const ms = Math.max(2, interval) * 1000;
    const timer = window.setInterval(() => dragRef.current?.go(1), ms);
    return () => window.clearInterval(timer);
  }, [autoplay, paused, count, interval]);

  if (!current) return null;

  const darkText = current.theme === "dark";

  return (
    <section
      className="hero-carousel"
      aria-roledescription="карусель"
      aria-label="Предложения магазина"
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
    >
      <LiquidDrag
        ref={dragRef}
        items={items}
        initialIndex={0}
        duration={0.85}
        dragSensitivity={1}
        distortion={1}
        dispersion={1}
        shine={1}
        titleSize={1}
        imageSize={1.08}
        rotateImages={false}
        fontFamily={fontFamily}
        fontWeight={600}
        maxDpr={2}
        draggable
        keyboard
        showArrows
        loop
        ariaLabel="Предложения магазина"
        onIndexChange={setIndex}
        onSettle={setSettled}
      />
      <div className={`hero-liquid-copy ${darkText ? "is-dark" : ""}`}>
        {current.kicker && <div className="hero-kicker text-sm uppercase tracking-[0.2em]">{current.kicker}</div>}
        {current.subtitle && <p className="hero-liquid-subtitle">{current.subtitle}</p>}
        <Link href={current.link || "/catalog"} className={`btn mt-4 w-fit ${darkText ? "" : "gold"}`}>
          {current.button_text || "Смотреть"}
        </Link>
      </div>
      {count > 1 && (
        <div className="hero-dots" role="tablist" aria-label="Слайды">
          {slides.map((slide, slideIndex) => (
            <button
              key={slide.id}
              type="button"
              role="tab"
              aria-selected={slideIndex === index}
              aria-label={`Слайд ${slideIndex + 1}: ${slide.title}`}
              className={slideIndex === index ? "is-active" : ""}
              onClick={() => dragRef.current?.goTo(slideIndex)}
            />
          ))}
        </div>
      )}
    </section>
  );
}
