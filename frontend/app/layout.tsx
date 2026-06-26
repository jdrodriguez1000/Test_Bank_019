// app/layout.tsx — Root layout (React Server Component)
// Design tokens aplicados vía globals.css (@theme inline + :root/.dark — L0 default, D-M)
import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Reservas Sala Comunitaria",
  description: "Sistema de reservas de la sala comunitaria",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="es" suppressHydrationWarning>
      <body>{children}</body>
    </html>
  );
}
