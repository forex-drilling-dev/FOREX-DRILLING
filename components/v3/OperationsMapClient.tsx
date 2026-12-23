"use client";

import dynamic from "next/dynamic";

// maplibre-gl weighs ~1 MB of JS + 70 KB of CSS. `ssr: false` (only legal in
// a "use client" file — see CLAUDE.md) keeps OperationsMap out of /contact's
// RSC payload entirely: with a server-side next/dynamic the client reference
// stayed in the payload, and the router's Link prefetch eagerly downloaded
// the whole maplibre chunk on every page whose nav links to /contact — i.e.
// all of them. This way the chunk only downloads when the map mounts.
// The loading placeholder mirrors OperationsMap's container so nothing
// shifts while the chunk streams in.
const LazyOperationsMap = dynamic(
  () => import("./OperationsMap").then((m) => m.OperationsMap),
  {
    ssr: false,
    loading: () => (
      <div
        aria-hidden
        className="relative aspect-[16/10] min-h-[340px] w-full overflow-hidden rounded-2xl bg-deep-navy"
      />
    ),
  },
);

interface Props {
  className?: string;
}

export function OperationsMapClient({ className }: Props) {
  return <LazyOperationsMap className={className} />;
}
