import { clsx, type ClassValue } from "clsx";
import { extendTailwindMerge } from "tailwind-merge";

// Sizes declared in globals.css. Unknown to tailwind-merge, they would pass for
// colours and get dropped next to a text-deep-navy.
const twMerge = extendTailwindMerge({
  extend: {
    theme: {
      text: ["display-xl", "display-lg", "display-md", "display-sm", "label", "mono-xs", "mono-sm"],
    },
  },
});

export function cn(...inputs: ClassValue[]): string {
  return twMerge(clsx(inputs));
}

export function padNumber(n: number, width = 2): string {
  return n.toString().padStart(width, "0");
}
