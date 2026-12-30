FROM caddy:2-alpine
COPY Caddyfile /etc/caddy/Caddyfile
RUN SITE_DOMAIN=example.com caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
