"use client";

import TiltedCard from "@/components/TiltedCard";

export function ProductPhotoTilt({ src, alt }: { src?: string; alt: string }) {
  if (!src) {
    return <div className="flex h-full items-center justify-center text-sm text-[var(--muted)]">СЫТЫЙ</div>;
  }

  return (
    <TiltedCard
      imageSrc={src}
      altText={alt}
      containerHeight="100%"
      containerWidth="100%"
      imageHeight="100%"
      imageWidth="100%"
      rotateAmplitude={12}
      scaleOnHover={1.05}
      glare={0.5}
      shadow={0.5}
      radius={0}
      showTooltip={false}
      flipOnClick={false}
      gyroscope={false}
      intro={false}
    />
  );
}
