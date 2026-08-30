import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ClimaScore — Hyperlocal Climate Risk Score for Land & Property",
  description: "Know the climate risk before you buy. ClimaScore provides hyperlocal environmental intelligence for informed land and property decisions across India.",
  keywords: "climate risk, property, land, India, environment, flood risk, water stress, heat risk",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap"
          rel="stylesheet"
        />
        <link
          rel="stylesheet"
          href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
          integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY="
          crossOrigin=""
        />
      </head>
      <body className="antialiased">
        {children}
      </body>
    </html>
  );
}
