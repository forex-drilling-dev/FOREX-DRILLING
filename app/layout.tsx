import type { Metadata } from "next";
import { fontDisplay, fontBody, fontMono } from "@/lib/fonts";
import { Nav } from "@/components/layout/Nav";
import { Footer } from "@/components/layout/Footer";
import { SkipLink } from "@/components/layout/SkipLink";
import { OrganizationSchema } from "@/components/seo/OrganizationSchema";
import "./globals.css";

const SITE_URL = "https://forexdrilling.com";

export const metadata: Metadata = {
  title: {
    default:
      "Forex Drilling — Specialty Drilling Contractor | Singapore & Papua New Guinea",
    template: "%s — Forex Drilling",
  },
  description:
    "Specialty drilling services for mining, exploration, civil, groundwater, and geothermal programs across the Asia-Pacific. Headquartered in Singapore, operating in Papua New Guinea.",
  metadataBase: new URL(SITE_URL),
  // NO site-wide canonical here: `alternates` set in a layout is inherited by
  // every page that doesn't override it, which made /about, /services, etc.
  // all declare "/" as their canonical (= "I am a duplicate of the homepage").
  // Each page now declares its own canonical in its metadata export.
  openGraph: {
    type: "website",
    siteName: "Forex Drilling",
    title:
      "Forex Drilling — Specialty Drilling Contractor | Singapore & Papua New Guinea",
    description:
      "Specialty drilling services for mining, exploration, civil, groundwater, and geothermal programs across the Asia-Pacific.",
    locale: "en_SG",
    url: "/",
  },
  // Google Search Console — domain ownership verification.
  // Renders as <meta name="google-site-verification" content="..." />.
  verification: {
    google: "ahtiFmTesApp0tL7Xu7j7YbcKysvJoQeRhJciQN8PI8",
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html
      lang="en"
      className={`${fontDisplay.variable} ${fontBody.variable} ${fontMono.variable}`}
    >
      <body className="bg-black text-fore antialiased">
        <SkipLink />
        <Nav />
        <main id="main">{children}</main>
        <Footer />
        <OrganizationSchema />
      </body>
    </html>
  );
}
