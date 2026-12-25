import type { Metadata } from "next";
import {
  PageHero,
  SectionHeading,
  Reveal,
  SectionLink,
  ServiceItemsList,
  type ServiceItem,
} from "@/components/v3";

export const metadata: Metadata = {
  title: "Drilling & Instrumentation Services",
  description:
    "Diamond, sonic, RC and directional drilling, geotechnical instrumentation (VWP, inclinometers), downhole services and data acquisition across the Asia-Pacific.",
  alternates: { canonical: "/services" },
};

function ServicesHero() {
  return (
    <PageHero
      badge="SERVICES"
      line1="Drilling &"
      line2="associated services."
      photo={{ src: "/images/rig-meadow.jpg", alt: "Forex Drilling rig deployed in open meadow terrain" }}
      body={
        <>
          A comprehensive range of drilling and associated services, supporting
          mining, exploration, civil infrastructure, groundwater, and
          geothermal programs.
        </>
      }
    />
  );
}

// Each item with a slug opens an in-page detail modal with a short
// explanation. Items without a slug render as plain text.
const drillingItems: ServiceItem[] = [
  { label: "Diamond drilling", slug: "diamond-drilling" },
  { label: "Sonic drilling", slug: "sonic-drilling" },
  { label: "Directional drilling and coring", slug: "directional-drilling" },
  { label: "Horizontal drilling (including depressurisation)", slug: "horizontal-drilling" },
  { label: "Air and mud rotary drilling", slug: "air-mud-rotary" },
  { label: "Reverse circulation (RC) drilling", slug: "reverse-circulation" },
  { label: "Standard Penetration Testing (SPT)", slug: "spt-push-tube" },
  { label: "Push tube sampling", slug: "push-tube-sampling" },
  { label: "Pumping and packer testing", slug: "pumping-packer-testing" },
  { label: "Downhole surveying (gyro, core orientation, deviation control)", slug: "downhole-surveying" },
  { label: "Gas and hot ground drilling (H2S and well control)", slug: "gas-hot-ground-drilling" },
];
const instrumentationItems: ServiceItem[] = [
  { label: "Vibrating Wire Piezometers (VWP)", slug: "vibrating-wire-piezometers" },
  { label: "Inclinometers", slug: "inclinometers" },
  { label: "Standpipe piezometers", slug: "standpipe-piezometers" },
  { label: "Monitoring systems installation and commissioning", slug: "monitoring-systems" },
];
const downholeItems: ServiceItem[] = [
  { label: "Geophysical logging", slug: "geophysical-logging" },
  { label: "Borehole surveying and deviation control", slug: "downhole-surveying" },
  { label: "Borehole integrity verification", slug: "borehole-integrity-verification" },
];

interface CategorySectionProps {
  id: string;
  bg: "white" | "deep";
  title: string;
  body: string;
  items: ServiceItem[];
}

function CategorySection({
  id, bg, title, body, items,
}: CategorySectionProps) {
  return (
    <section id={id} className={`relative scroll-mt-[100px] py-12 md:py-32 ${bg === "deep" ? "bg-deep" : "bg-white"}`}>
      <div className="mx-auto flex max-w-[1500px] flex-col gap-10 px-6 md:gap-14 md:px-14">
        {/* Header: full-width, heading on top so the bullet list
            below can spread into 2 cols. Avoids the empty left-column gap
            the previous side-by-side layout produced. */}
        <Reveal className="flex max-w-[820px] flex-col gap-5">
          <SectionHeading line1={title} />
          {body && (
            <p className="font-sans" style={{ fontSize: "clamp(14px, 4vw, 16px)", lineHeight: "1.7", color: "var(--color-muted)" }}>
              {body}
            </p>
          )}
        </Reveal>

        {/* Bullet list — 2 cols on md+, 1 col on mobile. Items with a
            detail page open an in-page modal (no navigation round-trip). */}
        <ServiceItemsList items={items} />
      </div>
    </section>
  );
}

function DataSection() {
  return (
    <section id="data" className="relative scroll-mt-[100px] bg-white py-12 md:py-32">
      <div className="mx-auto flex max-w-[1500px] flex-col gap-14 px-6 md:px-14">
        <Reveal className="flex flex-col gap-5 max-w-[820px]">
          <SectionHeading line1="Data acquisition & digital." />
          <p className="font-sans" style={{ fontSize: "clamp(14px, 4vw, 16px)", lineHeight: "1.7", color: "var(--color-muted)" }}>
            Forex Drilling integrates advanced data acquisition systems to
            improve accuracy, traceability, and overall drilling outcomes.
            Field data is reliable, structured, and directly usable by
            client technical teams.
          </p>
        </Reveal>

        <div className="grid gap-10 md:grid-cols-2 md:gap-16">
          <div className="border-t-2 border-amber pt-6">
            <p className="font-display text-label font-bold uppercase text-muted">Digital Platform</p>
            <a
              href="https://www.kruxanalytics.com"
              target="_blank"
              rel="noopener noreferrer"
              className="mt-3 inline-block align-top transition-opacity hover:opacity-80"
              aria-label="Krux Analytics — opens in new tab"
            >
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/krux-logo.svg"
                alt="Krux Analytics"
                width={180}
                height={56}
                className="h-12 w-auto md:h-14"
              />
            </a>
            <p className="mt-5 font-sans" style={{ fontSize: "15px", lineHeight: "1.7", color: "var(--color-muted)" }}>
              Digital platform for data collection, reporting, and operational
              monitoring, ensuring drilling data is captured accurately and
              consistently throughout the project, with structured outputs
              ready for client technical teams.
            </p>
          </div>
          <div className="border-t-2 border-amber pt-6">
            <p className="font-display text-label font-bold uppercase text-muted">Downhole Telemetry</p>
            {/* As tall as the Krux logo, so both paragraphs start level. */}
            <h3 className="mt-3 flex h-12 items-center font-display text-display-md font-bold uppercase text-deep-navy md:h-14">MWD</h3>
            <p className="mt-5 font-sans" style={{ fontSize: "15px", lineHeight: "1.7", color: "var(--color-muted)" }}>
              Measurement While Drilling collects downhole parameters during
              operations. When properly interpreted, this data provides
              valuable insights into ground conditions, supports geological
              and geotechnical understanding, and enhances decision-making.
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}

export default function ServicesPage() {
  return (
    <>
      <ServicesHero />
      <CategorySection
        id="drilling" bg="deep"
        title="Drilling services."
        body=""
        items={drillingItems}
      />
      <CategorySection
        id="instrumentation" bg="white"
        title="Instrumentation installation."
        body=""
        items={instrumentationItems}
      />
      <CategorySection
        id="downhole" bg="deep"
        title="Downhole services."
        body=""
        items={downholeItems}
      />
      <DataSection />
      <NextPageStrip />
    </>
  );
}

function NextPageStrip() {
  return (
    <section className="relative bg-deep py-14 md:py-20">
      <div className="mx-auto flex max-w-[1500px] justify-center px-6 md:px-14">
        <SectionLink href="/fleet" label="Fleet" />
      </div>
    </section>
  );
}
