import type { ReactNode } from "react";
import { blurPlaceholder, optimizedSrc } from "@/lib/images";
import { NavyBlob } from "./NavyBlob";
import { YellowBadge } from "./YellowBadge";
import { CircleImageRing } from "./CircleImageRing";
import { BgGreyShape } from "./BgGreyShape";

type Props = {
  /** Yellow asymmetric badge label, e.g. "ABOUT" */
  badge: string;
  /** First line of the H1 — navy text inside the blob */
  line1: string;
  /** Second line of the H1 — yellow text inside the blob.
   *  Pass an empty string for single-line titles (service detail pages). */
  line2: string;
  /** Body paragraph rendered after the title (small, muted on navy) */
  body: ReactNode;
  /** Circle photo anchored at viewport right */
  photo: { src: string; alt: string };
};

/**
 * Shared inner-page hero.
 *
 * Two completely different compositions per breakpoint — not a scaled
 * desktop:
 *
 * - **Mobile / tablet (<lg)**: native vertical card. Banner photo (16:10)
 *   at the top with the yellow badge floating over its bottom-left, a
 *   tight navy panel directly underneath holding the heading + body.
 *   No giant 260px circle, no oversized blob — dense, scannable,
 *   ~480px tall total.
 * - **Desktop (lg+)**: full-bleed editorial poster, unchanged.
 */
export function PageHero({ badge, line1, line2, body, photo }: Props) {
  const headingText = line2 ? `${line1} ${line2}` : line1;
  // Both hero visuals share the 960w "-sm" file: the banner renders ≤1023 CSS
  // px wide and the circle at 320px, so the 1920w original was pure waste
  // (and downloaded twice — once per breakpoint variant, one always hidden).
  const smWebp = optimizedSrc(photo.src, "sm");
  const smAvif = smWebp.startsWith("/images/optimized/")
    ? smWebp.replace(/\.webp$/, ".avif")
    : null;
  const blur = blurPlaceholder(photo.src);
  return (
    <section className="relative w-full overflow-hidden">
      {/* Preload the LCP photo at high priority (React hoists these into
          <head>). `media` picks one variant per viewport; `type` gates the
          AVIF preload to browsers that support it. */}
      {smAvif ? (
        <>
          <link
            rel="preload"
            as="image"
            type="image/avif"
            href={smAvif}
            media="(max-width: 1023px)"
            fetchPriority="high"
          />
          <link
            rel="preload"
            as="image"
            href={smWebp}
            media="(min-width: 1024px)"
            fetchPriority="high"
          />
        </>
      ) : (
        <link rel="preload" as="image" href={smWebp} fetchPriority="high" />
      )}

      {/* Single canonical <h1>. The visual variants both use aria-hidden
          so the static DOM exposes exactly one heading per page. */}
      <h1 className="sr-only">{headingText}</h1>

      {/* ─── Mobile / tablet — native vertical card ───────────────── */}
      <div className="relative flex flex-col bg-white pt-[var(--spacing-nav)] lg:hidden">
        {/* Banner photo — full width, 16:10. Replaces the 260px circle,
            which was too dense visually for small screens. */}
        <div className="relative aspect-[16/10] w-full overflow-hidden">
          {/* Hand-rolled <picture> — the static export can't emit srcsets
              (see HeroImage in app/page.tsx). AVIF only below lg: at lg+
              this banner is display:none and its <img> fallback resolves to
              the same -sm.webp the desktop circle uses, so the two slots
              share ONE download per viewport instead of two. */}
          <picture>
            {smAvif && (
              <source
                media="(max-width: 1023px)"
                type="image/avif"
                srcSet={smAvif}
              />
            )}
            <img
              src={smWebp}
              alt={photo.alt}
              fetchPriority="high"
              decoding="async"
              className="parallax-img absolute inset-0 h-full w-full object-cover"
              // Inline blur preview until the real pixels arrive — same data
              // URL next/image used, so there is no white flash.
              style={
                blur
                  ? {
                      backgroundImage: `url("${blur}")`,
                      backgroundSize: "cover",
                      backgroundPosition: "50% 50%",
                      backgroundRepeat: "no-repeat",
                    }
                  : undefined
              }
            />
          </picture>
          {/* Soft navy fade at the bottom so the badge sits cleanly on it. */}
          <div
            aria-hidden
            className="absolute inset-x-0 bottom-0 h-24 bg-gradient-to-t from-deep-navy/60 to-transparent"
          />
          {/* Yellow badge anchored to the bottom-left of the banner. */}
          <div className="absolute bottom-3 left-4">
            <YellowBadge size="sm">{badge}</YellowBadge>
          </div>
        </div>

        {/* Navy panel — tight, scoped to content. No left margin, full
            bleed. Padding sized for thumb reach, not editorial breathing. */}
        <div className="relative bg-deep-navy px-5 py-7 sm:px-6 sm:py-8">
          <p
            aria-hidden="true"
            className="font-display font-extrabold uppercase leading-[1.05] text-on-navy"
            style={{
              fontSize: "clamp(22px, 6.4vw, 28px)",
              letterSpacing: "0.3px",
            }}
          >
            {line1}
            {line2 && (
              <>
                <br />
                <span className="text-amber">{line2}</span>
              </>
            )}
          </p>
          <p
            className="mt-3 font-sans font-normal text-on-navy-muted"
            style={{ fontSize: "14px", lineHeight: "1.6" }}
          >
            {body}
          </p>
        </div>

        {/* Soft navy → white transition under the panel so the hero
            doesn't end on a hard seam against the first content section. */}
        <div
          aria-hidden
          className="h-12 w-full bg-gradient-to-b from-deep-navy to-white"
        />
      </div>

      {/* ─── Desktop — full-bleed editorial poster (lg+) ─────────── */}
      <div className={`relative hidden pt-[var(--spacing-nav)] lg:block ${body ? "h-[680px]" : "h-[640px]"}`}>
        <BgGreyShape className="top-[120px] right-[-50px]" />

        <div
          className="absolute top-[110px] z-[3]"
          style={{ left: "clamp(40px, 4vw, 100px)" }}
        >
          <YellowBadge>{badge}</YellowBadge>
        </div>

        <NavyBlob
          className="absolute top-[140px] left-0 z-[2]"
          style={{
            width: "clamp(560px, 46vw, 720px)",
            paddingLeft: "clamp(40px, 4vw, 80px)",
            paddingRight: "clamp(40px, 4vw, 60px)",
            paddingTop: "100px",
            paddingBottom: "40px",
          }}
        >
          <p
            aria-hidden="true"
            className="font-display font-extrabold uppercase leading-[1.05] text-on-navy"
            style={{
              fontSize: "clamp(32px, 2.6vw, 44px)",
              letterSpacing: "0.5px",
              marginBottom: line2 ? 0 : "28px",
            }}
          >
            {line1}
            {line2 && (
              <>
                <br />
                <span className="text-amber">{line2}</span>
              </>
            )}
          </p>
          <p
            className="mt-7 font-sans font-normal text-on-navy-muted"
            style={{ fontSize: "15px", lineHeight: "1.7", maxWidth: "440px" }}
          >
            {body}
          </p>
        </NavyBlob>

        <div
          className="absolute top-[180px] z-[5]"
          // Explicit width: an absolutely-positioned box shrink-wraps, and
          // the ring's max-width:100% resolves against it — without this
          // the circle collapses to 0 (364 = size 320 + 2×22 ring offset).
          style={{ right: "clamp(60px, 7vw, 200px)", width: "364px" }}
        >
          {/* No `priority`: on phones this circle is display:none and its
              eager preload still downloaded, competing with the banner (the
              real LCP). Lazy skips it entirely there; on desktop the hidden
              banner has already fetched the same -sm.webp, so the circle is
              a cache hit the moment it lays out. */}
          <CircleImageRing
            src={photo.src}
            alt={photo.alt}
            size={320}
            ringOffset={22}
          />
        </div>
      </div>
    </section>
  );
}
