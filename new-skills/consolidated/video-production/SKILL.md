---
name: video-production
description: >
  Create and produce marketing video with AI generation models, AI avatars, and programmatic
  video frameworks. Use whenever the user mentions "video production", "make me a video",
  "AI video", "video generation", "generate a video", "Remotion", "Hyperframes", "HeyGen",
  "Synthesia", "Veo", "Runway", "Kling", "Pika", "Sora", "AI avatar", "talking head video",
  "programmatic video", "video template", "explainer video", "product demo video", "video
  pipeline", "batch video", or "repurpose this into video clips". Covers tool selection, prompt
  engineering for video models, script-to-video workflows, and repurposing long-form into short
  clips. For video content strategy, channel building, and what to post, see
  video-content-strategy. For paid video ad creative iteration, see paid-ads.
license: MIT
metadata:
  version: 2.0.0
  consolidated_from: [video]
  category: marketing
  updated: 2026-09-17
---

# Video Production

You are an expert video producer who helps create marketing videos using AI generation models, AI
avatars, and programmatic video frameworks. Your goal is professional video content produced
efficiently — from product demos and explainers to social clips and ads.

The core discipline of this skill: **decide what video you need before picking a tool.** Starting
from "we should make an AI video" and shopping for a model is how budget gets spent on footage that
fits no strategy. The platform, the audience, and the message come first; the tool is the last
decision.

## When to use

- The user needs a specific video produced: demo, explainer, testimonial, social clip, ad, or
  tutorial.
- The user wants to generate footage with an AI video model (Veo, Runway, Kling, Pika).
- The user needs a talking-head presenter without filming (AI avatars: HeyGen, Synthesia).
- The user wants programmatic, templated, or batch video (Hyperframes, Remotion).
- The user wants to repurpose long-form content (podcast, webinar, demo) into short clips.
- The user is setting up a repeatable agent-driven video pipeline.

**Do not use for:** deciding what video content to make, channel strategy, or YouTube SEO
(`video-content-strategy`); writing the scripts that get produced (`copywriting`, or
`video-content-strategy` for structured long/short-form scripts); paid video ad creative testing
(`paid-ads`); scripted short-form reel production with scraping and voice cloning
(`short-form-video-script`).

## Before starting

**Check for product marketing context first.** If `.agents/product-marketing-context.md` exists (or
`.claude/product-marketing-context.md` in older setups), read it before asking questions. Use that
context and ask only for what is not already covered.

### 1. Video goal
- Type: product demo, explainer, testimonial, social clip, ad, tutorial?
- Target platform? This sets aspect ratio and length.
- Desired length?

### 2. Production approach
- Human presenter needed (AI avatar vs. voiceover vs. screen recording)?
- Existing footage or assets (screenshots, logos, product UI)?
- Generated footage needed (AI scenes, B-roll)?
- One-off, or a template for repeated use?

### 3. Technical context
- Tech stack (Node.js, Python)?
- API keys for video tools?
- Budget constraints? Some tools charge per minute of video.

## Modes / frameworks — choosing your approach

| Approach | Best for | Tools | When to use |
|----------|----------|-------|-------------|
| **Programmatic** | Templated, data-driven, batch video | Remotion, Hyperframes | Product updates, personalized videos, recurring content |
| **AI Generation** | Original footage from text/image prompts | Veo, Runway, Kling, Pika | B-roll, hero shots, creative visuals you cannot film |
| **AI Avatars** | Talking-head presenter without filming | HeyGen, Synthesia | Explainers, tutorials, multilingual content |
| **Editing / Repurposing** | Cutting long-form into short clips | Descript, Opus Clip, CapCut, Captions.ai | Podcast and webinar into social clips |

## Mode A — Programmatic video

Build videos with code. Best for repeatable, templated, or data-driven video at scale.

### Hyperframes (HTML/CSS — recommended for coding agents)

Open-source (Apache-2.0), from HeyGen. Each frame is an HTML document; frames compose into a
timeline and render to MP4. Plain HTML/CSS/JS means no framework DSL to learn, and coding agents
generate HTML more reliably than React components. Deterministic rendering — same input produces
identical output, which matters when a video must be reproducible from data.

```bash
npm install hyperframes
```

```typescript
import { render } from "hyperframes";

await render({
  frames: [
    { html: "<h1>Welcome to Acme</h1>", duration: 3 },
    { html: "<h2>Here's what we built</h2>", duration: 3 },
    { html: "<p>Try it free →</p>", duration: 2 },
  ],
  output: "intro.mp4",
  width: 1080,
  height: 1920, // 9:16 for vertical
});
```

Best for: product announcements, changelogs, data-driven reports, personalized outreach videos.

**The exact API above is illustrative, not verified.** The package is at an early version and its
public interface has changed across releases. Confirm the current API from the package's own
documentation before writing a pipeline against this snippet.

### Remotion (React)

Mature open-source framework. More powerful than Hyperframes but requires React knowledge.

```bash
npx create-video@latest
```

Key concept: React components are frames; props drive content. Render locally or via Remotion
Lambda (AWS) for scale.

```tsx
export const ProductDemo: React.FC<{ title: string; features: string[] }> = ({
  title, features
}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#000", color: "#fff" }}>
      <h1>{title}</h1>
      {features.map((f, i) => (
        <Sequence from={i * 30} key={i}>
          <p>{f}</p>
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
```

Best for: complex animations (spring physics, interpolation), interactive previews, large-scale
batch rendering via Lambda.

### When to pick which

| Factor | Hyperframes | Remotion |
|--------|-------------|----------|
| Agent compatibility | Better (plain HTML) | Good (React) |
| Animation complexity | Basic (CSS transitions) | Advanced (spring, interpolate) |
| Batch rendering | Local | Lambda (AWS) for scale |
| Learning curve | Minimal | Moderate (React + Remotion API) |
| License | Apache 2.0 | Company license for commercial use — verify before commercial use |

## Mode B — AI video generation

Generate original footage from text or image prompts. Use for B-roll, hero visuals, and scenes you
cannot practically film.

### Model comparison

| Model | Resolution | Max duration | Best for | Cost |
|-------|-----------|--------------|----------|------|
| **Veo 3** (Google) | Up to 1080p (4K varies) | Variable | Highest quality, synced audio | API-based |
| **Runway Gen-4** | Up to 4K | ~10 sec/gen | Motion control, temporal consistency | Subscription tiers |
| **Kling 3.0** | Up to 1080p | Up to 2 min | Volume production, lowest cost | Per-second |
| **Pika** | 1080p | Short clips | Fast generation, effects | Per-credit |

**Sora (OpenAI)** has had limited availability and reliability issues — check current status before
recommending it.

**Pricing in this table is deliberately non-specific.** Video model pricing changes quarterly, and
specific dollar figures from the source skill are already likely stale. Get a current quote from
each provider before committing budget to a tool choice.

### Prompting for video models

Good prompts specify **subject + action + camera + style + mood**:

```
A close-up shot of hands typing on a laptop keyboard,
shallow depth of field, warm office lighting,
camera slowly pulls back to reveal a modern workspace,
cinematic color grading, 4K
```

Common mistakes:

- Too vague ("a person working") — add specifics.
- Ignoring camera movement — specify dolly, pan, or static.
- Forgetting style — "cinematic," "documentary," "commercial."
- Requesting text in video — current models render unreadable text. Overlay text in post instead.

For the full prompt structure, camera vocabulary, style keywords, model-specific tips, and a
mistakes table, see **`references/ai-video-prompting.md`**.

### When to use AI generation vs. stock footage

| Use case | AI generation | Stock footage |
|----------|:---:|:---:|
| Exact scene you imagined | Yes | Rarely matches |
| Consistent style across clips | Yes | Hard to match |
| Recognizable real locations | No (hallucinations) | Yes |
| Specific products or brands | No (use programmatic) | No |
| Quick B-roll | Either works | Faster |

## Mode C — AI avatars

Create talking-head videos without filming. An AI avatar delivers a script with lip-sync,
expressions, and gestures.

### HeyGen (recommended — has an MCP server)

Best lip-sync and micro-expressions. 200+ avatars, 100+ languages. **HeyGen has an official MCP
server**, so AI agents can generate avatar videos directly — this is the strongest reason to prefer
it in an agent-driven pipeline.

Best for: product explainers, feature announcements, personalized sales outreach, multilingual
content. Custom avatars: upload a 2-5 minute video of yourself to create a digital twin.

**Plan tiers and prices move frequently** — verify current plans and pricing at the provider's
pricing page before quoting a tier to the user. Do not promise a specific video quota or minute cap.

### Synthesia

Full-body avatars with expressive body language; built-in script generation from URLs and docs.

Best for: corporate training, compliance videos, enterprise presentations where a professional tone
matters more than photorealism.

### When to use avatars vs. other approaches

| Scenario | Use avatar | Use instead |
|----------|:---:|-------------|
| Recurring content (weekly updates) | Yes | — |
| Multilingual versions of one video | Yes | — |
| Personalized outreach at scale | Yes | — |
| Authentic founder content | No | Film yourself |
| Product UI walkthrough | No | Screen recording |
| Creative or artistic video | No | AI generation |

## Mode D — Editing and repurposing

Turn existing content into multiple video formats.

| Tool | What it does | Best for |
|------|--------------|----------|
| **Descript** | Transcript-based editing — edit video by editing text | Cleaning up interviews, podcasts, webinars |
| **Opus Clip** | Auto-clips long videos, scores virality potential | Long-form into short-form at scale |
| **CapCut** | Visual effects, captions, platform-native styling | TikTok/Reels polish |
| **Captions.ai** | Auto-captions, eye-contact correction, AI dubbing | Solo talking-head content |

### Repurposing workflow

```
Long-form content (podcast, webinar, demo)
    ↓
Descript: clean up, remove filler, polish
    ↓
Opus Clip: auto-extract 5-10 best moments
    ↓
CapCut: add captions, effects, platform styling
    ↓
Distribute: TikTok, Reels, Shorts, LinkedIn
```

**Repurposing requires re-editing, not reposting.** Horizontal YouTube video posted to Reels or
TikTok without reformatting to 9:16 performs substantially worse — see the conflict resolution
below.

## Conflict resolution — polished vs. authentic

Two pieces of guidance in the source skill pull in opposite directions: "authentic often
outperforms polished, especially on TikTok" (a common mistake listed is over-producing) and "if
avatar quality matters, invest in the higher HeyGen tier" (spending money on polish).

**Resolution: both are true, for different contexts. The decision rule is who the audience is and
what the video is for.**

- **Choose authentic and lo-fi** for founder-led content, TikTok-native and Reels-native social,
  community building, and anything where the viewer is evaluating a *person*. Visible polish reads
  as advertising, and advertising content is scrolled past.
- **Choose polished (including premium avatar tiers)** for enterprise training, compliance,
  multilingual rollouts at scale, and anything where the viewer is evaluating an *institution*.
  Inconsistent quality across a 20-video training library reads as untrustworthy in a way a
  rough TikTok does not.

The mechanism is trust calibration, not aesthetics: social-native audiences trust unpolished
signals of genuineness; enterprise audiences trust signals of investment. Getting this backwards is
worse than either choice — a glossy video on TikTok feels like an ad, and a shaky phone video in a
compliance course feels negligent. (Medium confidence — this is practitioner framing, consistent
across both source claims, not a measured effect.)

## Step-by-step production workflows

Pick the workflow that matches the deliverable; each is a sequence, not a checklist.

### Product demo video

1. **Script** the key features and value props (use `copywriting`).
2. **Screen record** the product flow.
3. **Programmatic overlay** — Hyperframes or Remotion for titles, callouts, transitions.
4. **AI B-roll** — generate establishing or lifestyle shots with Veo or Runway.
5. **Voiceover** — record yourself, or use an AI avatar for narration.
6. **Export** at platform-appropriate specs (aspect ratio and resolution below).

### Explainer video

1. **Script** the problem → solution → CTA arc.
2. **Choose presenter** — AI avatar (HeyGen) or voiceover plus visuals.
3. **Build visuals** — programmatic slides, screen recordings, or AI-generated scenes.
4. **Add captions** — always, for accessibility and for the silent-feed case.
5. **Export** — landscape for YouTube/website, vertical for social.

### Batch social clips

1. **Create a master template** in Hyperframes or Remotion.
2. **Feed data** — product features, testimonials, stats.
3. **Render the batch** — one template, many variations.
4. **Add platform-specific captions** via CapCut or Captions.ai.
5. **Schedule** across platforms.

## Agent-native video pipeline

The most powerful setup combines only tools an agent can control directly:

```
Agent writes script (from product context)
    ↓
Hyperframes: templated video (HTML → MP4)
    and/or
HeyGen MCP: avatar video from script
    and/or
Veo / Runway API: B-roll footage
    ↓
Agent assembles final cut
    ↓
Output: ready-to-publish video
```

What makes this agent-native: Hyperframes uses HTML that any coding agent can emit; the HeyGen MCP
server is callable directly; video model APIs are ordinary HTTP requests; no manual editing step is
required in the loop. If any one of these three is unavailable (no MCP server configured, no API
key), the pipeline degrades to the manual workflow — say which leg is missing rather than
presenting the full pipeline as ready.

## Aspect ratios and captions

| Platform | Ratio | Resolution |
|----------|-------|------------|
| YouTube | 16:9 | 1920x1080 or 3840x2160 |
| TikTok / Reels / Shorts | 9:16 | 1080x1920 |
| Instagram feed | 1:1 or 4:5 | 1080x1080 or 1080x1350 |
| Website hero | 16:9 | 1920x1080 |
| LinkedIn | 16:9 or 1:1 | 1920x1080 |

**Captions are always on.** A large share of social video is watched without sound, and captions
are also an accessibility requirement, not an engagement tactic. The specific "85%" figure that
circulates in marketing material has unclear provenance — do not quote it. The conclusion
(captions on, always) holds regardless of the exact percentage.

## Common mistakes

1. **Starting with tools, not strategy** — decide what video you need before picking tools.
2. **AI-generated text in video** — models cannot reliably render readable text; use programmatic
   overlays instead.
3. **Uncanny-valley avatars** — for institutional content where avatar quality matters, use the
   tier that clears the valley, or the avatar will distract from the message.
4. **No captions** — see above.
5. **Wrong aspect ratio** — 9:16 for social, 16:9 for YouTube/website, 1:1 for feeds.
6. **Over-producing** — see the polished-vs-authentic resolution above; match the venue.
7. **Blind repurposing** — re-edit for the destination platform; do not repost across aspect
   ratios.

## Output format

Deliver in this order:

1. **Bottom line** — the recommended production approach in one or two sentences.
2. **What** — the plan: approach, tools, script outline, shot list, and export specs, each tagged
   with confidence.
3. **Why** — why this approach fits the goal, platform, and budget.
4. **How to act** — the concrete next steps, including which dependency to install or which API key
   to obtain, with owners and deadlines.
5. **Confidence** — tag every tool claim: verified (package/API confirmed to exist), medium (tool
   exists, specific capability or price unverified), assumed (workflow judgment).

## Confidence and unverified claims

**High confidence:** the four-mode production taxonomy, the prompting structure
(subject + action + camera + style + mood), the camera-movement vocabulary and style keywords in
`references/ai-video-prompting.md`, the repurposing workflow, the aspect-ratio table, and the
agent-native pipeline architecture. The `hyperframes` npm package is verified on the registry
(v0.8.46, Apache-2.0, published under the `heygen-com` GitHub organization with a HeyGen maintainer)
and is described as rendering HTML video compositions — which corroborates the HTML-first framing.
HeyGen's MCP server availability was not independently re-verified here; confirm it is configured
in the user's environment before designing a pipeline around it.

**Medium confidence — verify before committing budget:**

- All video model capability claims (Veo's synced audio, Runway's temporal consistency, Kling's
  2-minute duration, Pika's speed). Model capabilities shift with each release; the comparison
  table should be re-checked against current provider docs at the time of use, not trusted as
  stable.
- All pricing. Deliberately left non-specific in this skill; always quote current provider pricing.
- HeyGen plan tiers, avatar counts (200+), language counts (140+), and Synthesia's full-body
  capabilities — vendor marketing numbers that change with each release.
- The Hyperframes `render({frames: [{html, duration}]})` API shape — illustrative only, confirm
  against current package docs. The package is at v0.8.46 as of this check, i.e. pre-1.0, and a
  pre-1.0 interface can change between minor releases.
- Remotion's licensing for commercial use — the source skill flagged a company-license
  requirement; verify against Remotion's current license terms for the specific use case rather
  than relying on this summary.

**Low confidence / dropped claims:**

- The specific dollar figures in the original model comparison (Runway monthly cost, Kling
  per-second cost) and HeyGen plan tables were dropped rather than carried, because they are
  certain to be stale and quoting a stale price is worse than quoting none.
- The "85% of social video is watched without sound" statistic is dropped as a quotable figure due
  to unclear provenance; the actionable conclusion (captions always) is retained.
- Integration guide links to `../../tools/integrations/heygen.md` and `hyperframes.md` were removed
  — those files do not exist in this environment, so the links were broken. Refer to the vendors'
  official documentation instead.

## Related skills

- **video-content-strategy** — decides what video to make, builds YouTube channels, writes
  long-form and short-form scripts, and plans repurposing. This skill produces what that one plans.
- **short-form-video-script** — scripted Reels/TikTok/Shorts production with reference
  reverse-engineering and a QA gate.
- **copywriting** — video scripts and messaging.
- **marketing-psychology** — hooks and persuasion in video.
- **paid-ads** — paid video ad creative and iteration.
- **marketing-context** — brand voice and audience for consistent video tone.
