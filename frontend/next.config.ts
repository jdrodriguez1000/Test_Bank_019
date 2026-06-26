// next.config.ts — Configuracion Next.js 15.x
// Security headers + CORS restrictivo (vector 5 §2.4, governance-weaver CP-03)
import type { NextConfig } from "next";

// Origenes permitidos en produccion — ajustar al dominio real en el Arnés 040/050.
// NUNCA usar "*" en produccion.
const ALLOWED_ORIGIN =
  process.env["NEXT_PUBLIC_ALLOWED_ORIGIN"] ?? "http://localhost:3000";

const nextConfig: NextConfig = {
  // ── Security headers (vector 5 §2.4) ─────────────────────────────────────
  // Aplicados a todas las rutas. Los valores por defecto son restrictivos;
  // los arneses 030/050 pueden aflojar solo lo que el negocio requiera con evidencia.
  async headers() {
    return [
      {
        source: "/(.*)",
        headers: [
          // Evita que el navegador incruste la app en iframes de terceros (clickjacking).
          { key: "X-Frame-Options", value: "DENY" },
          // Desactiva el MIME sniffing (evita ejecucion de archivos mal tipados).
          { key: "X-Content-Type-Options", value: "nosniff" },
          // Fuerza HTTPS durante 1 año, incluyendo subdominios.
          {
            key: "Strict-Transport-Security",
            value: "max-age=31536000; includeSubDomains",
          },
          // Politica de referrer conservadora.
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
          // Desactiva APIs de hardware innecesarias.
          {
            key: "Permissions-Policy",
            value: "camera=(), microphone=(), geolocation=()",
          },
          // Content Security Policy restrictiva por defecto.
          // Los arneses 030/050 amplian 'script-src' o 'connect-src' solo si hay necesidad probada.
          {
            key: "Content-Security-Policy",
            value: [
              "default-src 'self'",
              "script-src 'self' 'unsafe-inline'", // Next.js RSC necesita inline scripts en dev
              "style-src 'self' 'unsafe-inline'", // Tailwind v4 + shadcn requieren inline styles
              `connect-src 'self' ${ALLOWED_ORIGIN}`,
              "img-src 'self' data: blob:",
              "font-src 'self'",
              "object-src 'none'",
              "frame-ancestors 'none'",
              "base-uri 'self'",
              "form-action 'self'",
            ].join("; "),
          },
        ],
      },
    ];
  },
};

export default nextConfig;
