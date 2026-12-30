"use client";

import { useEffect, useState } from "react";
import MetallicPaint from "@/components/MetallicPaint";

export function BrandLogo({
  name,
  subtitle,
  size = "md",
}: {
  name: string;
  subtitle?: string;
  size?: "md" | "lg";
}) {
  const [fontFamily, setFontFamily] = useState('Unbounded, "Unbounded Fallback", sans-serif');
  const [webgl, setWebgl] = useState(false);
  const [painted, setPainted] = useState(false);

  useEffect(() => {
    const probe = document.createElement("span");
    probe.className = "display";
    probe.style.position = "absolute";
    probe.style.visibility = "hidden";
    document.body.appendChild(probe);
    setFontFamily(getComputedStyle(probe).fontFamily || 'Unbounded, "Unbounded Fallback", sans-serif');
    probe.remove();
    const canvas = document.createElement("canvas");
    setWebgl(Boolean(canvas.getContext("webgl2")));
  }, []);

  useEffect(() => {
    setPainted(false);
  }, [name]);

  const markReady = () => {
    requestAnimationFrame(() => {
      requestAnimationFrame(() => setPainted(true));
    });
  };

  return (
    <div className="brand-logo">
      <div className={`brand-logo-word ${size === "lg" ? "brand-logo-word-lg" : ""}`}>
        <div
          className={`${size === "lg" ? "display text-3xl" : "display text-2xl"} brand-logo-fallback-text ${painted ? "brand-logo-fallback" : ""}`}
        >
          {name}
        </div>
        {webgl && fontFamily ? (
          <div
            className={size === "lg" ? "brand-logo-paint-lg" : "brand-logo-paint"}
            aria-hidden="true"
            style={{ opacity: painted ? 1 : 0 }}
          >
            <MetallicPaint
              text={name}
              fontFamily={fontFamily}
              fontWeight={700}
              color="#c6a15b"
              density={2}
              softness={0.1}
              dispersion={0.3}
              distortion={0.07}
              edgeBend={0.6}
              angle={70}
              scale={0.96}
              speed={1}
              rotation={0}
              mouseTilt={0.5}
              dpr={3}
              intro={false}
              onReady={markReady}
              onReset={() => setPainted(false)}
            />
          </div>
        ) : null}
      </div>
      {subtitle ? (
        <div className="text-[11px] uppercase tracking-[0.18em] text-[var(--muted)]">{subtitle}</div>
      ) : null}
    </div>
  );
}
