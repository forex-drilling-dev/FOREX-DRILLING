import type { Metadata } from "next";
import { ContactForm } from "@/components/forms/ContactForm";
// Deliberately NOT from the barrel, and behind ssr:false — see
// OperationsMapClient for why (1 MB maplibre chunk containment).
import { OperationsMapClient } from "@/components/v3/OperationsMapClient";
import {
  YellowBadge,
  SectionHeading,
  BgGreyShape,
  Reveal,
  SectionLink,
} from "@/components/v3";

export const metadata: Metadata = {
  title: "Contact",
  description:
    "Discuss your drilling program with the Forex Drilling team. Offices in Singapore and Port Moresby, Papua New Guinea — operating across the Asia-Pacific.",
  alternates: { canonical: "/contact" },
};

export default function ContactPage() {
  // Compact, so the four facts read as data and not as four sub-sections.
  const dtCls = "font-display text-label font-bold uppercase text-muted";

  return (
    <section className="relative overflow-hidden bg-white pt-[calc(var(--spacing-nav)+24px)] pb-16 md:pt-[calc(var(--spacing-nav)+48px)] md:pb-32">
      <BgGreyShape className="top-[80px] right-[-100px] hidden lg:block" />

      <div className="relative mx-auto grid grid-cols-1 max-w-[1500px] gap-10 px-6 md:px-14 lg:grid-cols-2 lg:grid-rows-[auto_1fr] lg:gap-x-12 lg:gap-y-8 xl:grid-cols-[6fr_7fr] xl:gap-x-20">
        {/* Intro, form, info. One column below lg, so the form comes before the
            addresses; on lg+ the info sits under the intro, left of the form. */}
        <Reveal className="flex flex-col gap-5 md:gap-8">
          <YellowBadge size="sm" className="self-start md:hidden">CONTACT</YellowBadge>
          <YellowBadge className="hidden self-start md:inline-flex">CONTACT</YellowBadge>

          <SectionHeading as="h1" line1="Let&rsquo;s discuss" line2="your program." />

          <p
            className="font-sans"
            style={{ fontSize: "clamp(14px, 4vw, 16px)", lineHeight: "1.6", color: "var(--color-muted)" }}
          >
            Whether you have a program to discuss, a technical question, or want
            to understand how we can support your project, we&rsquo;re ready to engage.
            Tell us about scope, location, and timeline, and we&rsquo;ll get back to
            you within one business day.
          </p>
        </Reveal>

        <Reveal className="lg:col-start-2 lg:row-span-2 lg:row-start-1" delay={120}>
          <ContactForm />
        </Reveal>

        <Reveal className="lg:row-start-2">
          <dl className="mt-1 flex flex-col gap-5 border-t border-border pt-6 md:gap-6 md:pt-8">
            <div>
              <dt className={dtCls}>Headquarters</dt>
              <dd className="mt-1 font-sans text-deep-navy md:mt-2" style={{ fontSize: "15px", lineHeight: "1.65" }}>
                1 North Bridge Road, #11-04<br />
                High Street Centre<br />
                Singapore 179094
              </dd>
            </div>
            <div>
              <dt className={dtCls}>Subsidiary</dt>
              <dd className="mt-1 font-sans text-deep-navy md:mt-2" style={{ fontSize: "15px", lineHeight: "1.65" }}>
                Level 5, Avara Annex Building<br />
                Brampton Street<br />
                Port Moresby, Moresby South District<br />
                National Capital District<br />
                Papua New Guinea
              </dd>
            </div>
            <div>
              <dt className={dtCls}>Scope</dt>
              <dd className="mt-1 font-sans text-deep-navy md:mt-2" style={{ fontSize: "15px" }}>
                Mining · Exploration · Civil · Groundwater · Geothermal
              </dd>
            </div>
            <div>
              <dt className={dtCls}>Email</dt>
              <dd className="mt-1 md:mt-2">
                <a
                  href="mailto:admin@forexdrilling.com"
                  className="font-sans text-deep-navy underline decoration-amber decoration-2 underline-offset-4 transition-colors duration-200 hover:decoration-deep-navy"
                  style={{ fontSize: "15px" }}
                >
                  admin@forexdrilling.com
                </a>
              </dd>
            </div>
          </dl>
        </Reveal>

        {/* Operations map — full width below the form/info columns */}
        <Reveal className="lg:col-span-2 lg:mt-12" delay={180}>
          <div className="mt-4 flex flex-col gap-4 md:mt-8">
            <SectionHeading line1="Where we operate." />
            <OperationsMapClient />
          </div>
        </Reveal>

        {/* Close the journey — /contact was a dead-end. Send the visitor
            back to the homepage so the next exploration starts naturally. */}
        <Reveal className="lg:col-span-2 lg:mt-12" delay={240}>
          <div className="mt-12 flex justify-center md:mt-16">
            <SectionLink href="/" label="Back to home" />
          </div>
        </Reveal>
      </div>
    </section>
  );
}
