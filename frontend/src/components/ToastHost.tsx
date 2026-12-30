"use client";

import { useEffect, useState } from "react";
import type { NoticeTone } from "./Notice";

type ToastItem = { id: number; message: string; tone: NoticeTone };

export function toast(message: string, tone: NoticeTone = "success") {
  window.dispatchEvent(new CustomEvent("sitiy-toast", { detail: { message, tone } }));
}

export function ToastHost() {
  const [items, setItems] = useState<ToastItem[]>([]);

  useEffect(() => {
    const onToast = (event: Event) => {
      const detail = (event as CustomEvent<{ message: string; tone?: NoticeTone }>).detail;
      if (!detail?.message) return;
      const id = Date.now() + Math.random();
      setItems((current) => [...current.slice(-3), { id, message: detail.message, tone: detail.tone || "success" }]);
      window.setTimeout(() => {
        setItems((current) => current.filter((item) => item.id !== id));
      }, 4200);
    };
    window.addEventListener("sitiy-toast", onToast);
    return () => window.removeEventListener("sitiy-toast", onToast);
  }, []);

  if (!items.length) return null;

  return (
    <div className="pointer-events-none fixed right-4 bottom-24 z-50 grid w-[min(92vw,360px)] gap-2 md:bottom-6">
      {items.map((item) => (
        <div key={item.id} className={`notice notice-${item.tone} pointer-events-auto shadow-lg`}>
          {item.message}
        </div>
      ))}
    </div>
  );
}
