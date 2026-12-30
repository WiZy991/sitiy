"use client";

import { ReactNode } from "react";
import AnimatedContent from "@/components/AnimatedContent";

export function Reveal({
  children,
  className = "",
  stagger = 0.08,
}: {
  children: ReactNode;
  className?: string;
  stagger?: number;
}) {
  return (
    <AnimatedContent
      className={className}
      distance={100}
      direction="vertical"
      duration={0.8}
      ease="power3.out"
      blur={0}
      stagger={stagger}
      threshold={0.1}
    >
      {children}
    </AnimatedContent>
  );
}
