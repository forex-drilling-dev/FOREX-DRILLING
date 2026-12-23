/** V3 — agency reference signature components */

// Anchors / shapes
export { NavyBlob }         from "./NavyBlob";
export { YellowBadge }      from "./YellowBadge";
export { SpeechBubble }     from "./SpeechBubble";
export { YellowWave }       from "./YellowWave";
export { BgGreyShape }      from "./BgGreyShape";
export { Crosshair }        from "./Crosshair";
export { DotsTrio }         from "./DotsTrio";

// Signature motif
export { DrillBitPin }      from "./DrillBitPin";

// Imagery
export { CircleImageRing }  from "./CircleImageRing";
export { OverlayImageCard } from "./OverlayImageCard";
// OperationsMap is intentionally NOT re-exported: maplibre-gl weighs ~1 MB
// of JS + 70 KB of CSS, and a barrel export pulled it into the shared chunk
// that every page downloads. Use OperationsMapClient (ssr:false wrapper),
// imported directly from "./OperationsMapClient" — see that file for why.

// Editorial typography
export { IndexNumber }      from "./IndexNumber";
export { SectionLabel }     from "./SectionLabel";
export { SectionDivider }   from "./SectionDivider";
export { SectionHeading }   from "./SectionHeading";
export { QuoteBlock }       from "./QuoteBlock";

// Content blocks
export { ProtocolGrid }     from "./ProtocolGrid";
export { StepRow }          from "./StepRow";
export { MarqueeStrip }     from "./MarqueeStrip";
export { StatStrip }        from "./StatStrip";
export { CtaBanner }        from "./CtaBanner";

// CTAs
export { PrimaryButton }    from "./PrimaryButton";
export { SectionLink }      from "./SectionLink";
export { HoverVideoLink }   from "./HoverVideoLink";
export { ServiceItemsList } from "./ServiceItemsList";
export { ImageLightbox }    from "./ImageLightbox";
export { NewsCard }         from "./NewsCard";
export { NewsList }         from "./NewsList";
export { NewsBody }         from "./NewsBody";
export type { ServiceItem } from "./ServiceItemsList";

// Inner-page hero composition
export { PageHero }         from "./PageHero";

// Animation
export { Reveal }           from "./Reveal";
export { StatCounter }      from "./StatCounter";
export { TaglineAnimated }  from "./TaglineAnimated";
export { HomeScrollSnap }   from "./HomeScrollSnap";
