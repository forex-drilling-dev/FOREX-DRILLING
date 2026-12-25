type Props = {
  line1: string;
  /** Second line, in amber */
  line2: string;
};

/** Full-width navy band holding one statement, as large as a page title. */
export function QuoteBlock({ line1, line2 }: Props) {
  return (
    <section className="bg-deep-navy py-20 md:py-32">
      <blockquote className="mx-auto max-w-[1500px] px-6 md:px-14">
        <p className="text-balance font-display text-display-lg font-bold uppercase text-on-navy">
          &ldquo;{line1}
          <br />
          <span className="text-amber">{line2}&rdquo;</span>
        </p>
      </blockquote>
    </section>
  );
}
