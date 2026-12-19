// emails/i18n/de.ts
// Must satisfy the Dictionary type exported from en.ts — add a key to en.ts
// and the compiler will flag it missing here.

import type { Dictionary } from "./en"

export const de: Dictionary = {
  welcome: {
    preview: (name: string) => `Willkommen bei MyApp, ${name}!`,
    heading: (name: string) => `Willkommen bei MyApp, ${name}!`,
    body: (days: number) => `Du hast ${days} Tage Zeit, alles zu erkunden.`,
    cta: "E-Mail-Adresse bestätigen",
  },
}
