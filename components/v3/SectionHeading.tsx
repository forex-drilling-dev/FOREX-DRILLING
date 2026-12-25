import { cn } from "@/lib/utils";

type Props = {
  line1: string;
  /** Second line of the title */
  line2?: string;
  className?: string;
  /** h2 for a section (default), h1 for the title of a page without a hero */
  as?: "h1" | "h2";
};

/** Title of a section, all navy: amber text fails WCAG AA on white and light grey. */
export function SectionHeading({ line1, line2, className, as: Tag = "h2" }: Props) {
  return (
    <Tag
      className={cn(
        "text-balance font-display font-bold uppercase text-deep-navy",
        Tag === "h1" ? "text-display-lg" : "text-display-md",
        className,
      )}
    >
      {line1}
      {line2 && (
        <>
          <br />
          {line2}
        </>
      )}
    </Tag>
  );
}
