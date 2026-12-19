// emails/lib/tracking.ts
//
// Adds UTM params to MARKETING/CTA links in the rendered HTML.
//
// Deliberately skips functional links — Unsubscribe, Privacy Policy, email
// preferences and any {{...}} provider placeholder. Reason: those URLs are
// contract URLs; appending utm_* can break token-based unsubscribe flows and
// pollutes compliance reporting.

export interface TrackingParams {
  campaign: string
  medium?: string
  source?: string
}

// Links whose href matches these are left untouched.
const SKIP_LINK = /unsubscribe|privacy|preferences|opt-?out/i

// Provider/ESP merge-token placeholders ({{...}}) are not http(s) URLs at all,
// so the http(s)-anchored regex below already excludes them.
const HREF_RE = /href="(https?:\/\/[^"]+)"/g

export function addTrackingParams(html: string, params: TrackingParams): string {
  const utmString = new URLSearchParams({
    utm_source: params.source ?? "email",
    utm_medium: params.medium ?? "transactional",
    utm_campaign: params.campaign,
  }).toString()

  return html.replace(HREF_RE, (match, url: string) => {
    if (SKIP_LINK.test(url)) return match

    // Idempotent: never double-append the same campaign params.
    if (url.includes(`utm_campaign=${encodeURIComponent(params.campaign)}`)) return match

    const separator = url.includes("?") ? "&" : "?"
    return `href="${url}${separator}${utmString}"`
  })
}
