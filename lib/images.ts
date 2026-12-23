import blurMap from "./blur-data.json";

const blurLookup = blurMap as Record<string, string>;

/**
 * Resolve a /images/foo.jpg path to its optimised WebP equivalent
 * /images/optimized/foo.webp. If the optimised file doesn't exist
 * (e.g. for project covers from Sanity), the original src is returned.
 *
 * `variant: "sm"` returns the 960w mobile file (foo-sm.webp) that
 * scripts/optimize-images.mjs generates alongside the 1920w hero file —
 * use it for anything that renders under ~480 CSS px.
 */
export function optimizedSrc(src: string, variant: "hero" | "sm" = "hero"): string {
  if (!src.startsWith("/images/") || src.startsWith("/images/optimized/")) {
    return src;
  }
  const stem = src.replace("/images/", "").replace(/\.(jpe?g|png)$/i, "");
  return `/images/optimized/${stem}${variant === "sm" ? "-sm" : ""}.webp`;
}

/**
 * Lookup the precomputed blur placeholder data URL for a given image.
 * Returns undefined if no preview exists (callers should branch on this).
 */
export function blurPlaceholder(src: string): string | undefined {
  return blurLookup[src];
}
