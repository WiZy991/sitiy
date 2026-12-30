"use client";

import { useEffect, useState } from "react";
import { clientApi } from "@/lib/api";
import type { HomeContent } from "@/lib/types";

export function CookieBanner() {
  const [visible, setVisible] = useState(false);
  const [text, setText] = useState("Мы используем cookie, чтобы сохранять корзину, вход и выбранный способ получения заказа.");

  useEffect(() => {
    setVisible(localStorage.getItem("sitiy_cookies_ok") !== "1");
    clientApi<HomeContent>("/content/home/")
      .then((home) => {
        if (home.site.cookie_text) setText(home.site.cookie_text);
      })
      .catch(() => undefined);
  }, []);

  if (!visible) return null;

  return (
    <div className="cookie-banner">
      <p>{text}</p>
      <button
        className="btn"
        type="button"
        onClick={() => {
          localStorage.setItem("sitiy_cookies_ok", "1");
          setVisible(false);
        }}
      >
        Понятно
      </button>
    </div>
  );
}
