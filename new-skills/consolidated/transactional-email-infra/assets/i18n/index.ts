// emails/i18n/index.ts
// Barrel + locale resolver. Templates import { t } and stay locale-agnostic.

import { en } from "./en"
import { de } from "./de"

export type Locale = "en" | "de"

const dictionaries = { en, de } as const

// Resolve from a runtime locale, falling back to English for any unknown value.
export function t(locale: string | undefined | null) {
  const key = (locale && locale in dictionaries ? locale : "en") as Locale
  return dictionaries[key]
}
