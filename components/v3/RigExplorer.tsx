"use client";

import { useEffect, useRef, useState, useSyncExternalStore, type ReactNode } from "react";
import { optimizedSrc } from "@/lib/images";
import { cn } from "@/lib/utils";
import type { PhotoView, RigScene, RigView } from "./rigScene";

type Row = {
  view: RigView;
  name: string;
  text?: string;
  figures?: string[];
};

// Figures: Boart Longyear LX6 (DB525) technical overview, January 2012.
const ROWS: Row[] = [
  { view: "rig", name: "Whole rig" },
  {
    view: "mast",
    name: "Mast and feed",
    text: "Chain feed on a mast that slides to the ground and drills from vertical to 45°.",
    figures: ["4 m stroke", "55 kN pullback"],
  },
  {
    view: "head",
    name: "Rotary head",
    text: "Two gears on one head. It shifts sideways to clear the hole when rods are pulled.",
    figures: ["2 gears", "3 m rods"],
  },
  {
    view: "cage",
    name: "Safety cage",
    text: "Interlocked doors keep hands away from the rod string while it turns.",
  },
  {
    view: "console",
    name: "Driller's console",
    text: "Drilling controls on a swing-out arm, so the driller stands clear of the hole.",
  },
  {
    view: "clamps",
    name: "Rod clamps",
    text: "A double hydraulic clamp grips the string to make and break rod joints.",
    figures: ["220 mm max. diameter"],
  },
  {
    view: "crawler",
    name: "Crawler and jacks",
    text: "Steel tracks to reach the hole, four hydraulic jacks to level the rig over it.",
    figures: ["6.5 t", "2 m wide"],
  },
];

const POSTER = "/images/rig-lx6-3d.png";

// Site photos the 3D view can fade into. rigScene.ts holds where each one was taken from;
// `focusX` is the horizontal object-position, for both the image and the camera.
const PHOTOS: Record<PhotoView, { src: string; alt: string; focusX: number }> = {
  rig: {
    src: "/images/rig-lx6-site.jpg",
    alt: "The Forex Drilling LX6 on a construction site in Singapore, seen from the rear right with its mast raised",
    focusX: 0.25,
  },
  cage: {
    src: "/images/rig-lx6-cage.jpg",
    alt: "Front of the LX6 on site: the yellow safety cage closed around the rotary head, above the rod clamps",
    focusX: 0.4,
  },
};
const PHOTO_VIEWS = Object.keys(PHOTOS) as PhotoView[];
const CHAPTER_TITLE = "font-display text-[22px] font-bold uppercase leading-tight text-on-navy";
const hasPhoto = (view: RigView): view is PhotoView => view in PHOTOS;

const CALM = "(prefers-reduced-motion: reduce)";
const watchCalm = (notify: () => void) => {
  const query = window.matchMedia(CALM);
  query.addEventListener("change", notify);
  return () => query.removeEventListener("change", notify);
};

/** Position in the tour, in chapters, from how far each one still is from its resting line. */
const tourPosition = (left: number[]) => {
  const next = left.findIndex((y) => y > 0);
  if (next === -1) return left.length - 1;
  const to = left[next] ?? 0;
  const from = left[next - 1];
  if (from === undefined) return -to / window.innerHeight; // still coming up the page
  return next - 1 + from / (from - to);
};

/** One step of the tour: its text rests under the title (lg) or under the model. */
function Chapter({ tour, children }: { tour: boolean; children: ReactNode }) {
  return (
    <div data-chapter className={tour ? "min-h-[86svh] lg:min-h-svh" : undefined}>
      <div
        className={cn(
          "flex flex-col items-start gap-4 pb-12 pt-7 font-sans text-on-navy-muted lg:pt-0",
          tour && "sticky top-[var(--pin)]",
        )}
        style={{ fontSize: "16px", lineHeight: "1.7" }}
      >
        {children}
      </div>
    </div>
  );
}

/**
 * The LX6 rig in 3D (/fleet). Scrolling plays a tour: the model turns, fades into a site
 * photo taken from the same spot, moves on to the mast and the cage. The visitor then gets
 * the camera. With reduced motion there is no tour, only that last part.
 *
 * Three.js and the 2.9 MB model are fetched when the section gets close to the viewport.
 * The poster holds the place until then, and stays if WebGL is unavailable.
 */
export function RigExplorer() {
  const sectionRef = useRef<HTMLElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const exploreRef = useRef<HTMLDivElement>(null);
  const photosRef = useRef<Partial<Record<PhotoView, HTMLImageElement>>>({});
  const sceneRef = useRef<RigScene | null>(null);
  const [status, setStatus] = useState<"idle" | "waiting" | "ready" | "failed">("idle");
  const [active, setActive] = useState<RigView>("rig");
  const [drilling, setDrilling] = useState(false);
  const [photo, setPhoto] = useState(false);
  const [loaded, setLoaded] = useState<PhotoView[]>([]);
  // Who holds the camera: the visitor, or the scroll.
  const [free, setFree] = useState(true);
  const calm = useSyncExternalStore(
    watchCalm,
    () => window.matchMedia(CALM).matches,
    () => false,
  );
  const tour = !calm && status !== "failed";

  useEffect(() => {
    const section = sectionRef.current;
    const canvas = canvasRef.current;
    if (!section || !canvas) return;
    let cancelled = false;

    const start = async () => {
      try {
        const { createRigScene } = await import("./rigScene");
        if (cancelled) return;
        const scene = await createRigScene(canvas, {
          reducedMotion: window.matchMedia(CALM).matches,
          photos: photosRef.current,
          focusX: { rig: PHOTOS.rig.focusX, cage: PHOTOS.cage.focusX },
          onLeavePhoto: () => setPhoto(false),
          onFree: (on) => {
            setFree(on);
            if (on) return;
            setActive("rig");
            setPhoto(false);
            setDrilling(false);
          },
        });
        if (cancelled) {
          scene.dispose();
          return;
        }
        sceneRef.current = scene;
        setStatus("ready");
      } catch (error) {
        console.error("LX6 3D model:", error);
        if (!cancelled) setStatus("failed");
      }
    };

    const near = new IntersectionObserver(
      ([entry]) => {
        if (!entry?.isIntersecting) return;
        near.disconnect();
        setStatus("waiting");
        void start();
      },
      { rootMargin: "600px" },
    );
    near.observe(section);
    return () => {
      cancelled = true;
      near.disconnect();
      sceneRef.current?.dispose();
      sceneRef.current = null;
    };
  }, []);

  // Scroll position to tour position.
  useEffect(() => {
    if (!tour || status !== "ready") return;
    const chapters = [...(sectionRef.current?.querySelectorAll("[data-chapter]") ?? [])];
    let frame = 0;
    const read = () => {
      frame = 0;
      const pin = parseFloat(getComputedStyle(chapters[0]?.firstElementChild ?? document.body).top);
      sceneRef.current?.setTour(
        tourPosition(chapters.map((el) => el.getBoundingClientRect().top - pin)),
      );
    };
    const request = () => {
      frame ||= requestAnimationFrame(read);
    };
    read();
    window.addEventListener("scroll", request, { passive: true });
    window.addEventListener("resize", request);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", request);
      window.removeEventListener("resize", request);
    };
  }, [tour, status]);

  // The photo on offer: only some views have one.
  const shot = hasPhoto(active) ? active : undefined;

  const show = (view: RigView) => {
    // The list can be reached a little before the tour is over: finish it.
    if (!free) exploreRef.current?.scrollIntoView();
    setActive(view);
    setPhoto(false);
    sceneRef.current?.focus(view);
  };
  const showPhoto = (view: PhotoView) => {
    setPhoto(true);
    setDrilling(false);
    sceneRef.current?.focusPhoto(view);
  };
  const toggleDrilling = () => {
    if (photo) show(active);
    setDrilling(!drilling);
    sceneRef.current?.setDrilling(!drilling);
  };

  const ready = status === "ready";

  return (
    <section
      ref={sectionRef}
      aria-labelledby="rig-3d-title"
      // --pin: the line chapters rest on, under the model or (lg) under the title.
      className="relative bg-deep-navy [--stage:min(125vw,54svh)] [--title:calc(clamp(24px,7svh,72px)+168px)] [--pin:calc(var(--spacing-nav)+var(--stage))] lg:[--pin:calc(var(--spacing-nav)+var(--title))]"
    >
      <div className="mx-auto max-w-[1500px] px-6 pb-14 pt-14 md:px-14 lg:pb-0 lg:pt-0">
        {/* lg: stays above the chapters, which slide away under it. */}
        <div
          className={cn(
            "flex flex-col gap-5 pb-8 lg:h-[var(--title)] lg:max-w-[340px] lg:pb-0 lg:pt-[clamp(24px,7svh,72px)]",
            tour && "lg:sticky lg:top-nav lg:z-10 lg:bg-deep-navy",
          )}
        >
          <p
            className="font-display font-bold uppercase text-amber"
            style={{ fontSize: "13px", letterSpacing: "0.18em" }}
          >
            03 <span className="text-white/40">&ndash;</span> Rig in 3D
          </p>
          <h2
            id="rig-3d-title"
            className="text-balance font-display font-bold uppercase leading-[0.98] text-on-navy"
            style={{ fontSize: "clamp(24px, 7vw, 46px)", letterSpacing: "-0.005em" }}
          >
            The LX6,
            <br />
            <span className="text-amber">up close</span>
          </h2>
        </div>

        {/* The model stays on screen for the whole section. lg: right two thirds of the
            band, faded on its left edge so the site ground melts into the navy instead of
            stopping short of the copy. */}
        <div className="contents lg:absolute lg:inset-y-0 lg:right-0 lg:left-[max(32%,430px)] lg:block">
          <div className="sticky top-nav z-10 -mx-6 h-[var(--stage)] overflow-hidden bg-deep-navy [container-type:size] md:-mx-14 lg:z-0 lg:mx-0 lg:h-[calc(100svh-var(--spacing-nav))] lg:bg-transparent lg:[mask-image:linear-gradient(to_right,transparent,black_22%)]">
            {/* eslint-disable-next-line @next/next/no-img-element -- static export: no optimizer */}
            <img
              src={optimizedSrc(POSTER, "sm")}
              alt=""
              loading="lazy"
              decoding="async"
              className={cn(
                "absolute inset-0 h-full w-full object-contain transition-opacity duration-500",
                ready ? "opacity-0" : status === "failed" ? "opacity-100" : "opacity-40",
              )}
            />
            {/* Under the canvas: the site shows up behind the model, which then gives way to
                the real rig. rigScene.ts drives both opacities. */}
            {status !== "idle" &&
              PHOTO_VIEWS.map((view) => (
                <picture key={view}>
                  <source
                    media="(max-width: 1023px)"
                    srcSet={optimizedSrc(PHOTOS[view].src, "sm")}
                  />
                  <img
                    ref={(image) => {
                      if (image) photosRef.current[view] = image;
                    }}
                    src={optimizedSrc(PHOTOS[view].src)}
                    alt={PHOTOS[view].alt}
                    decoding="async"
                    onLoad={() => setLoaded((views) => [...views, view])}
                    style={{ objectPosition: `${PHOTOS[view].focusX * 100}% 50%` }}
                    className="absolute inset-y-0 right-0 h-full w-full max-w-[133.34cqh] object-cover opacity-0 lg:[mask-image:linear-gradient(to_right,transparent,black_18%)]"
                  />
                </picture>
              ))}
            <div
              className={cn(
                "absolute inset-0 transition-opacity duration-500",
                ready ? "opacity-100" : "opacity-0",
              )}
            >
              <canvas
                ref={canvasRef}
                role="img"
                aria-label="3D model of the Forex Drilling LX6 crawler rig with its mast raised, safety cage, control console and rod rack, on steel plates over red mud"
                className={cn("h-full w-full", free && "cursor-grab active:cursor-grabbing")}
              />
            </div>
            {/* Preview of what the click brings up, in the same spot both ways. At the top: that
                is sky on the photos, and opening a row does not push it off screen. */}
            {ready && free && shot && loaded.includes(shot) && (
              <button
                type="button"
                aria-label={photo ? "Show the 3D model" : "Show the site photo"}
                onClick={() => (photo ? show(shot) : showPhoto(shot))}
                className="group absolute right-4 top-4 w-[100px] border border-white/70 bg-deep-navy text-on-navy shadow-deep transition-colors duration-200 hover:border-amber hover:text-amber md:w-[144px] lg:right-8 lg:top-8 lg:w-[168px]"
              >
                <picture>
                  {!photo && (
                    <source media="(max-width: 1023px)" srcSet={optimizedSrc(PHOTOS[shot].src, "sm")} />
                  )}
                  <img
                    src={photo ? optimizedSrc(POSTER, "sm") : optimizedSrc(PHOTOS[shot].src)}
                    alt=""
                    className="block aspect-[4/3] w-full object-cover object-bottom"
                  />
                </picture>
                <span
                  className="block px-2.5 py-1.5 text-left font-sans"
                  style={{ fontSize: "14px" }}
                >
                  {photo ? "3D model" : "Site photo"}
                </span>
              </button>
            )}
            {status === "waiting" && (
              <p
                role="status"
                className="absolute inset-x-0 bottom-6 flex items-center justify-center gap-3 font-sans text-on-navy-muted"
                style={{ fontSize: "14px" }}
              >
                <span
                  aria-hidden
                  className="h-4 w-4 animate-spin rounded-full border-2 border-white/25 border-t-amber"
                />
                Loading the 3D model
              </p>
            )}
          </div>
        </div>

        <div className="lg:relative lg:z-[5] lg:max-w-[340px]">
          <div>
            <Chapter tour={tour}>
              <p>
                Our Boart Longyear LX6 at work in Singapore, modelled from site photos.
              </p>
            </Chapter>
            {tour && (
              <>
                <Chapter tour>
                  <h3 className={CHAPTER_TITLE}>On site in Singapore</h3>
                  <p>The same rig, photographed on the job.</p>
                </Chapter>
                {ROWS.filter(({ view }) => view === "mast" || view === "cage").map((row) => (
                  <Chapter key={row.view} tour>
                    <h3 className={CHAPTER_TITLE}>{row.name}</h3>
                    <p>{row.text}</p>
                    {row.figures && (
                      <p
                        className="flex flex-wrap gap-x-5 font-mono text-on-navy"
                        style={{ fontSize: "13px" }}
                      >
                        {row.figures.map((figure) => (
                          <span key={figure}>{figure}</span>
                        ))}
                      </p>
                    )}
                  </Chapter>
                ))}
                {/* At the foot of the screen for the whole tour. The band hides the next
                    chapter as it comes up behind. */}
                <p className="sticky bottom-0 bg-deep-navy pb-6 pt-4 lg:pb-8">
                  <a
                    href="#lx6-explore"
                    className="border-b border-white/40 pb-0.5 font-sans text-on-navy transition-colors duration-200 hover:border-amber hover:text-amber"
                    style={{ fontSize: "15px" }}
                  >
                    Skip to the interactive model
                  </a>
                </p>
              </>
            )}
          </div>

          <div
            ref={exploreRef}
            id="lx6-explore"
            data-chapter
            className="flex scroll-mt-[var(--pin)] flex-col items-start gap-6 pt-7 lg:min-h-[calc(100svh-var(--pin))] lg:pb-10 lg:pt-0"
          >
            {status !== "failed" && (
              <p
                className="font-sans text-on-navy-muted"
                style={{ fontSize: "16px", lineHeight: "1.7" }}
              >
                Drag to turn it, or pick a part to move in.
              </p>
            )}
            <ul className="flex w-full flex-col border-b border-white/15">
              {ROWS.map(({ view, name, text, figures }) => {
                const open = active === view;
                return (
                  <li key={view} className="border-t border-white/15">
                    <button
                      type="button"
                      aria-expanded={text ? open : undefined}
                      aria-current={!text && open ? "true" : undefined}
                      onClick={() => show(open ? "rig" : view)}
                      className={cn(
                        "flex w-full items-center justify-between gap-4 py-2.5 text-left font-display uppercase transition-colors duration-200 hover:text-amber",
                        open ? "text-amber" : "text-on-navy",
                      )}
                      style={{ fontSize: "14px", letterSpacing: "0.06em" }}
                    >
                      {name}
                      <span className="flex items-center gap-4">
                        {hasPhoto(view) && status !== "failed" && (
                          <span
                            className="font-sans normal-case text-on-navy-muted"
                            style={{ fontSize: "13px", letterSpacing: "0" }}
                          >
                            Photo
                          </span>
                        )}
                        <span aria-hidden className="relative h-3 w-3 shrink-0">
                          {text && (
                            <>
                              <span className="absolute inset-x-0 top-1/2 h-px bg-current" />
                              <span
                                className={cn(
                                  "absolute inset-y-0 left-1/2 w-px bg-current transition-transform duration-300",
                                  open && "scale-y-0",
                                )}
                              />
                            </>
                          )}
                        </span>
                      </span>
                    </button>
                    {text && (
                      <div
                        className="grid transition-[grid-template-rows] duration-300 ease-out"
                        style={{ gridTemplateRows: open ? "1fr" : "0fr" }}
                      >
                        <div className="overflow-hidden" inert={!open}>
                          <p
                            className="pt-1 font-sans text-on-navy-muted"
                            style={{ fontSize: "14px", lineHeight: "1.6" }}
                          >
                            {text}
                          </p>
                          <p
                            className="flex flex-wrap gap-x-5 pb-4 pt-2 font-mono text-on-navy"
                            style={{ fontSize: "13px" }}
                          >
                            {figures?.map((figure) => (
                              <span key={figure}>{figure}</span>
                            ))}
                          </p>
                        </div>
                      </div>
                    )}
                  </li>
                );
              })}
            </ul>
            {status !== "failed" && (
              <button
                type="button"
                disabled={!ready}
                aria-pressed={drilling}
                onClick={toggleDrilling}
                className="self-start bg-amber px-7 py-3.5 font-display font-bold uppercase text-deep-navy transition-colors duration-200 hover:bg-amber-dim disabled:opacity-50"
                style={{ fontSize: "12px", letterSpacing: "0.12em" }}
              >
                {drilling ? "Stop drilling" : "Start drilling"}
              </button>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
