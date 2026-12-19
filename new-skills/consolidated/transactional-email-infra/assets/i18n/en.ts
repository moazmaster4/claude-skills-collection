// emails/i18n/en.ts
// Typed translation keys. Every entry must exist in every locale — the
// Locale type in index.ts enforces this at compile time.

export const en = {
  welcome: {
    preview: (name: string) => `Welcome to MyApp, ${name}!`,
    heading: (name: string) => `Welcome to MyApp, ${name}!`,
    body: (days: number) => `You've got ${days} days to explore everything.`,
    cta: "Confirm Email Address",
  },
} as const

export type Dictionary = typeof en
