import type { Metadata } from "next";
import {
  PageHero,
  SectionHeading,
  CircleImageRing,
  Reveal,
  SectionLink,
} from "@/components/v3";

// Operating model: three columns, no numbers (they are not steps).
const PILLARS = [
  {
    title: "Versatility",
    body:
      "We prioritise deploying crews and equipment capable of covering multiple scopes of work, reducing the need for multiple rigs on site. This improves efficiency, reduces downtime, and simplifies project execution in often complex environments.",
  },
  {
    title: "Resilience",
    body:
      "Built into how we operate, through our people, our equipment, and our systems. We are structured to maintain performance under pressure, adapt to changing ground conditions, and continue delivering safely and reliably in challenging environments.",
  },
  {
    title: "Reliability",
    body:
      "Structured preventative maintenance programs, regular inspections, and disciplined field practices ensure high rig availability, consistent productivity, and dependable project delivery.",
  },
] as const;

const STRENGTHS = [
  {
    title: "High-Quality Data",
    body: "Executing drilling programs to produce reliable data for high-confidence interpretation and modelling.",
  },
  {
    title: "Critical Engineering",
    body: "Data that underpins geotechnical, environmental, groundwater, and resource decisions.",
  },
  {
    title: "Integrated Solutions",
    body: "Proposing practical, solution-driven approaches, from selecting methods to turnkey projects.",
  },
  {
    title: "Beyond Minimums",
    body: "Working closely with clients to identify risks and exceed standard requirements for successful outcomes.",
  },
] as const;

export const metadata: Metadata = {
  // `absolute` skips the "%s | Forex Drilling" template (double brand suffix).
  title: { absolute: "About Forex Drilling: Specialty Drilling Contractor" },
  description:
    "Forex Drilling is a specialist drilling contractor supporting mining, exploration, civil, groundwater, and geothermal programs across the Asia-Pacific region. Headquartered in Singapore, operating in Papua New Guinea.",
  alternates: { canonical: "/about" },
};

// ─── HERO — shared full-bleed editorial poster (PageHero) ────────────────────

function AboutHero() {
  return (
    <PageHero
      badge="ABOUT"
      line1="Built on Drilling."
      line2="Driven by Delivery."
      photo={{ src: "/images/rig-forest.jpg", alt: "Drilling rig in forested terrain" }}
      body={null}
    />
  );
}

// ─── WHO WE ARE — text left of the spine, circle photo + backing right ──────

function WhoWeAre() {
  return (
    <section className="relative z-10 py-16 md:py-32">
      <div className="mx-auto grid max-w-[1500px] grid-cols-1 items-center gap-12 px-6 md:px-14 lg:grid-cols-2 lg:gap-20">
        <Reveal className="flex flex-col gap-6">
          <SectionHeading line1="Who we are." />
          <p
            className="font-sans font-medium"
            style={{ fontSize: "15px", lineHeight: "1.6", color: "var(--color-fore)" }}
          >
            Our team combines strong operational experience with a clear
            understanding of geotechnical, hydrogeological, grade control,
            structural geology, resource geology, and exploration requirements.
          </p>

          <ul className="mt-4 flex flex-col">
            {STRENGTHS.map((item) => (
              <li key={item.title} className="flex flex-col gap-2 border-t border-border py-5">
                <h3 className="font-display text-display-sm font-bold uppercase text-deep-navy">
                  {item.title}
                </h3>
                <p className="font-sans" style={{ fontSize: "15px", lineHeight: "1.6", color: "var(--color-muted)" }}>
                  {item.body}
                </p>
              </li>
            ))}
          </ul>
        </Reveal>

        <Reveal from="right" delay={120} className="hidden justify-center lg:flex">
          <div className="relative">
            {/* Navy backing panel — gives the photo visual mass. */}
            <span
              aria-hidden
              className="absolute -bottom-7 -right-7 hidden rounded-[2rem] bg-surface sm:block"
              style={{ width: "82%", height: "82%" }}
            />
            <CircleImageRing
              src="/images/rig-vertical-clean.jpg"
              alt="Forex Drilling vertical rig on a prepared drill pad"
              size={360}
              ringOffset={18}
              className="relative z-[1]"
            />
          </div>
        </Reveal>
      </div>
    </section>
  );
}

// ─── OPERATING MODEL ────────────────────────────────────────────────────────

function OperatingModel() {
  return (
    <section className="relative py-16 md:py-32">
      <div className="mx-auto max-w-[1500px] px-6 md:px-14">
        <Reveal className="flex flex-col gap-10 md:gap-14">
          <SectionHeading line1="Operating model." />
          {/* One hairline between items: above each when stacked, beside each in columns. */}
          <ul className="grid divide-y divide-border lg:grid-cols-3 lg:divide-x lg:divide-y-0">
            {PILLARS.map((pillar) => (
              <li
                key={pillar.title}
                className="flex flex-col gap-3 py-7 first:pt-0 last:pb-0 lg:px-10 lg:py-0 lg:first:pl-0 lg:last:pr-0"
              >
                <h3 className="font-display text-display-sm font-bold uppercase text-deep-navy">
                  {pillar.title}
                </h3>
                <p
                  className="max-w-[65ch] font-sans"
                  style={{ fontSize: "15px", lineHeight: "1.7", color: "var(--color-muted)" }}
                >
                  {pillar.body}
                </p>
              </li>
            ))}
          </ul>
        </Reveal>
      </div>
    </section>
  );
}

export default function AboutPage() {
  return (
    <>
      <div className="relative bg-white">
        <AboutHero />
        <WhoWeAre />
        <OperatingModel />
      </div>
      <NextPageStrip />
    </>
  );
}

function NextPageStrip() {
  return (
    <section className="relative bg-white py-16 md:py-20">
      <div className="mx-auto flex max-w-[1500px] justify-center px-6 md:px-14">
        <SectionLink href="/services" label="Services" />
      </div>
    </section>
  );
}
