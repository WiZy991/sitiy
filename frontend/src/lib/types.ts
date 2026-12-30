export type Category = {
  id: number;
  name: string;
  slug: string;
  description: string;
  image: string;
  seo_title: string;
  seo_description: string;
  seo_h1: string;
  show_in_header?: boolean;
  children: Category[];
};

export type HomeContent = {
  site: {
    name: string;
    tagline: string;
    brand_subtitle: string;
    about_short: string;
    footer_text: string;
    cookie_text: string;
    search_placeholder: string;
    catalog_title: string;
    hits_title: string;
    new_title: string;
    promo_title: string;
    faq_title: string;
    manufacturers_title: string;
    seo_title: string;
    seo_description: string;
    carousel_autoplay?: boolean;
    carousel_interval?: number;
  };
  shop: {
    phone: string;
    email: string;
    work_hours: string;
    opens_at: string;
    closes_at: string;
    city_delivery_price: string | number;
    free_delivery_from: string | number;
    min_order_amount?: string | number;
  };
  loyalty: { is_enabled: boolean; cashback_percent: string | number };
  pickup_points: { name: string; address: string; work_hours: string }[];
  advantages: { id: number; title: string; text: string }[];
  menu: { id: number; label: string; url: string; location: "header" | "footer" }[];
};

export type Manufacturer = {
  id: number;
  name: string;
  slug: string;
  logo: string;
};

export type Product = {
  id: number;
  name: string;
  slug: string;
  sku: string;
  short_description: string;
  price: string | number;
  old_price: string | number | null;
  unit_label: string;
  weight_grams: number | null;
  stock: string | number;
  min_quantity: string | number;
  quantity_step: string | number;
  in_stock: boolean;
  is_new: boolean;
  is_popular: boolean;
  is_promo: boolean;
  is_recommended: boolean;
  image: string;
  category_slug: string;
  category_name: string;
  manufacturer?: { name: string; slug: string } | null;
  description?: string;
  composition?: string;
  storage_conditions?: string;
  shelf_life?: string;
  seo_title?: string;
  seo_description?: string;
  seo_h1?: string;
  images?: { id: number; url: string; alt: string; is_main: boolean }[];
  attributes?: { name: string; value: string }[];
  related?: Product[];
  category?: Category;
};

export type CartItem = {
  id: number;
  product_id: number;
  slug: string;
  name: string;
  sku: string;
  price: string | number;
  old_price: string | number | null;
  quantity: string | number;
  unit_label: string;
  line_total: string | number;
  status: string;
  message: string;
  image: string;
};

export type Cart = {
  items: CartItem[];
  warnings: { sku: string; name: string; message: string }[];
  promo_code: string;
  promo_applied: boolean;
  subtotal: string | number;
  discount_amount: string | number;
  bonus_spent: string | number;
  bonus_available: string | number;
  delivery_price: string | number;
  delivery_zone: string;
  min_order_amount: string | number;
  free_delivery_from: string | number;
  total: string | number;
  items_count: number;
  can_checkout: boolean;
  repeat_warnings?: string[];
};

export type User = {
  id: number;
  username: string;
  first_name: string;
  last_name: string;
  email: string;
  phone: string;
  bonus_balance: string | number;
  role: string;
};

export type Order = {
  number: string;
  status: string;
  status_display: string;
  fulfillment_display: string;
  payment_method_display: string;
  payment_status_display: string;
  customer_name: string;
  customer_phone: string;
  address_text: string;
  pickup_point_name: string;
  delivery_date: string | null;
  slot_label: string;
  comment: string;
  courier_comment?: string;
  leave_at_door?: boolean;
  replacement_policy?: string;
  subtotal: string | number;
  discount_amount: string | number;
  bonus_spent: string | number;
  delivery_price: string | number;
  total: string | number;
  created_at: string;
  items: { product_name: string; sku: string; unit_label: string; price: string | number; quantity: string | number; line_total: string | number }[];
  history: { status_display: string; comment: string; created_at: string }[];
};

export type Paginated<T> = {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
};
