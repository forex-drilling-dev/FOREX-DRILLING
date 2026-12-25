import { cn } from "@/lib/utils";

type Item = { code: string; label: string };

type Props = {
  items: Item[];
  className?: string;
};

/**
 * Grid of protocols: each cell is a code and its label under a hairline.
 * Used for HSE protocols (SOP / JSEA / PTW / Take 5 / TBX / PPE).
 *
 * Layout: 2-up phone, 3-up tablet, 6-up desktop. No side padding, so the
 * first column stays on the page's left edge.
 */
export function ProtocolGrid({ items, className }: Props) {
  return (
    <div
      className={cn(
        "grid grid-cols-2 gap-x-6 gap-y-8",
        "sm:grid-cols-3 lg:grid-cols-6",
        className,
      )}
    >
      {items.map((p) => (
        <div
          key={p.code}
          className="flex flex-col gap-2 border-t border-border pt-5"
        >
          <p
            className="font-display text-display-sm font-bold text-deep-navy"
          >
            {p.code}
          </p>
          <p
            className="font-display text-label uppercase text-muted"
          >
            {p.label}
          </p>
        </div>
      ))}
    </div>
  );
}
