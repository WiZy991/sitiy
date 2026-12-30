import { clientApi } from "./api";
import type { Cart } from "./types";

let inflight: Promise<Cart> | null = null;

export function fetchCart() {
  if (!inflight) {
    inflight = clientApi<Cart>("/cart/").finally(() => {
      inflight = null;
    });
  }
  return inflight;
}
