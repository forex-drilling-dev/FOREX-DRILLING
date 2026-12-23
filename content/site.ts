export const site = {
  name: "Forex Drilling",
  legalName: "Forex Drilling Pte. Ltd.",
  tagline: "Specialty drilling services · Asia-Pacific",
  hq: "Singapore",
  operations: ["Papua New Guinea", "Asia-Pacific"],
  nav: [
    { label: "About", href: "/about" },
    { label: "Services", href: "/services" },
    { label: "Fleet", href: "/fleet" },
    { label: "HSE", href: "/hse" },
    { label: "Quality", href: "/quality" },
    { label: "Projects", href: "/projects" },
    { label: "News", href: "/news" },
    { label: "Contact", href: "/contact" },
  ],
  footer: {
    // Shorter than on /contact, same places.
    offices: [
      {
        label: "Headquarters",
        lines: ["1 North Bridge Road, #11-04", "High Street Centre", "Singapore 179094"],
      },
      {
        label: "Subsidiary",
        lines: ["Level 5, Avara Annex Building", "Brampton Street, Port Moresby", "Papua New Guinea"],
      },
    ],
    email: "admin@forexdrilling.com",
  },
} as const;
