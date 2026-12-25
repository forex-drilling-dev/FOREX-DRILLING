@AGENTS.md

# FOREX DRILLING: PROJECT RULES FOR CLAUDE CODE

Corporate website of a drilling contractor (Singapore, Papua New Guinea). Site copy is in English.

Sources of truth, in this order: `app/globals.css` (tokens), `lib/fonts.ts` (fonts), then `DESIGN.md` for composition and motifs only: its hex values and Montserrat font stack predate the client's official brand charter.

`ERP/` holds separate git repositories and `video/` holds offline renders. Neither is part of the site: leave them out of searches, and keep `ERP/` excluded in `tsconfig.json` and `eslint.config.mjs`.

## Stack (as built, do not upgrade without explicit instruction)

- Next.js 16.2 App Router, React 19, TypeScript strict (`noUncheckedIndexedAccess` is on), pnpm 10
- Tailwind CSS v4: CSS-first config via `@theme` in `app/globals.css` (NO `tailwind.config.ts`)
- Sanity (news), react-hook-form + zod (contact form), maplibre-gl (contact map), Framer Motion 12

## Commands

- `pnpm dev`
- `pnpm lint`: 3 `react-hooks/set-state-in-effect` errors are already there (CustomCursor, Reveal, StatCounter). If it runs out of memory, a compiled folder is missing from the ignores in `eslint.config.mjs`.
- `pnpm exec tsc --noEmit`: must be clean.
- `rm -rf out && pnpm build` before any delivery: `distDir` is `out`, so `pnpm dev` writes there too.
- `pnpm deploy:studio` deploys the Sanity Studio.

## Hosting: static export on Apache, no Node runtime

- `output: "export"`: no API routes, server actions, ISR (`revalidate`), middleware / proxy, or `headers` / `redirects` in `next.config.ts`.
- Contact form: `components/forms/ContactForm.tsx` posts to `public/contact.php`, the only server-side code.
- News: fetched in the browser from the Sanity CDN, so publishing needs no rebuild. `/news/<slug>/` is an Apache rewrite to `app/news/article/page.tsx`. Details in `docs/cms.md`.
- Security headers, CSP, caching and rewrites live in `public/.htaccess`. A new external origin (image, script, API) must be added to the CSP. A new site domain must be added to Sanity CORS, otherwise the news list silently shows its empty state.
- Each page declares its own `alternates.canonical` (the `app/news/article` shell has none). Never put one in `app/layout.tsx`: every page would inherit it.

## Design tokens (V3, light theme)

**Never hardcode hex values.** Existing exceptions: `app/opengraph-image.tsx`, `OperationsMap.tsx`, `AnimatedLogoMark.tsx`.

**Trap:** token names survived from the old dark theme, but their values were inverted. `black` is WHITE and `fore` is DARK NAVY.

| Token | Value | Use |
|---|---|---|
| `bg-white` (`black` is the same white) | `#FFFFFF` | Page background. Never write `text-black`: it renders white |
| `bg-deep` | `#F4F5F7` | Alternate section background |
| `bg-surface` | `#163767` | Primary navy: panels |
| `bg-deep-navy` / `text-deep-navy` | `#11284E` | Footer and dark panels / primary text on light (`text-fore` is the same colour) |
| `border-border` | `#E5E7EB` | Hairlines |
| `text-amber` / `bg-amber` | `#E3AA00` | Single accent: fills, rules, CTAs. As text, on navy only |
| `amber-dim` | `#B58800` | Amber button hover, state lines on white (3.24:1): active nav link, form fields |
| `text-muted` | `#475467` | Secondary text on light |
| `text-subtle` | `#98A2B3` | Decorative only: too light for text on white (WCAG AA) |
| `text-on-navy` / `text-on-navy-muted` | `#FFFFFF` / `#CBD5E1` | Headings / body on navy |

Shadows: `shadow-card`, `shadow-deep`, `shadow-navy`, `shadow-bubble`, `shadow-image`.

## Fonts

- `font-display` = Goldman 400/700: H1, H2, stats, uppercase labels
- `font-sans` = Parkinsans 300/400/500: body. Heavier weights are not loaded, so no `font-semibold` or `font-bold` on it
- `font-mono` = IBM Plex Mono 400/500: technical labels only
- Type scale in `globals.css`, never a hand-written title size: `text-display-lg` page title, `text-display-md` section title, `text-display-sm` sub-title, `text-label` uppercase labels (`text-display-xl` is the homepage tagline). A new `--text-*` token must also be listed in `lib/utils.ts`, otherwise `cn()` drops it next to a text colour

## Alignment

- One left edge for the logo, content and footer: 1500px wide, 24px margins, 56px from `md` (`Container`, or `mx-auto max-w-[1500px] px-6 md:px-14`)
- In the absolutely placed heroes, use `var(--edge)` for `left`, `right` and paddings

## Components

- Build pages from `components/v3/` (`PageHero`, `SectionHeading`, `SectionLink`, `PrimaryButton`...), imported from the `@/components/v3` barrel.
- Exception: import the map from `@/components/v3/OperationsMapClient`, never through the barrel. maplibre-gl weighs about 1 MB and would load on every page.
- `components/ui/` is left over from V2: only `Container` is in use. `Blob` relies on a `.blob-morph` class that no longer exists.
- Named exports everywhere; default export only for files Next.js requires it in (`page.tsx`, `layout.tsx`...).

## Motion

- Scroll entrances: `<Reveal>` (CSS + IntersectionObserver). Framer Motion is only used by `TaglineAnimated`, and only in `"use client"` files. `FadeIn`, `Stagger`, `CountUp` and `Marquee` are unused.
- Continuous loops: CSS keyframes only.
- `globals.css` neutralises CSS animations under `prefers-reduced-motion`. Any JS-driven motion must check it itself, as `Reveal` and `HomeScrollSnap` do.

## Images

- Originals go in `public/images/`. `prebuild` generates `public/images/optimized/` (AVIF and WebP, 1920w and `-sm` 960w) and `lib/blur-data.json`: never edit those by hand.
- Use `optimizedSrc(src)`, or `optimizedSrc(src, "sm")` under about 480 CSS px, with `blurPlaceholder(src)`, from `lib/images.ts`.
- `images.unoptimized` is on, so `next/image` emits no `srcset`. For large hero images, write a `<picture>` as in `PageHero.tsx`.

## Next.js 16 specifics

- Route params are async: `const { slug } = await params`
- `ssr: false` in `dynamic()` is only legal inside a `"use client"` file. Pattern: `components/v3/OperationsMapClient.tsx`
- Pages must NOT add `<main>`: `app/layout.tsx` already provides it
- In Tailwind v4, write `var(--spacing-nav)`, not `theme(spacing.nav)`

## Accessibility

- `SkipLink` stays the first element of the layout, and the amber `:focus-visible` ring in `globals.css` stays visible
- WCAG AA contrast minimum. On white, `amber` (2.1:1) always fails, and `amber-dim` (3.24:1) only passes from 24px, or 19px bold. On light backgrounds, all text is navy or `text-muted`

## Forbidden

- `any`, hardcoded hex colours (outside the exceptions above)
- Purple gradients, glassmorphism, generic AI aesthetics
