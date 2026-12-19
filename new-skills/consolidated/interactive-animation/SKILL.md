---
name: interactive-animation
description: "Stateful, designer-authored interactive vector animation with Rive — state machines, inputs, ViewModel data binding, and custom events. Use when an animation must react to input or reflect live data rather than just play. Triggers on: Rive, .riv files, rive-react, @rive-app, state machine animation, interactive vector animation, animation with inputs (boolean/number/trigger), ViewModel data binding, two-way animation data binding, animated component with logic, game-like UI, designer-created animation with runtime control, or when Lottie is not enough because the animation needs state."
license: MIT
metadata:
  version: 1.0.0
  category: engineering
  domain: creative / web
  consolidated_from:
    - rive-interactive
  sibling_skills:
    - web-animation-lib
    - animated-ui-components
    - page-transitions
  updated: 2026-09-20
---

# Interactive Animation — Rive State Machines, Inputs & Data Binding

Stateful interactive vector animation. The animation is **authored by a designer
in the Rive editor** (exported as a `.riv` file) and **driven at runtime by
code**: which state it is in, what its inputs are, what data it displays, and
what it tells the app back.

**Principle: if the animation only plays, this is the wrong skill.** Rive's cost
is justified only by *state*, *input*, or *two-way data*. A looping spinner, a
hover color change, a scroll fade-in, or a designer's After Effects timeline all
belong elsewhere (see "Sibling boundaries" below). Reach for this skill when the
animation must *decide* or *reflect data*.

This skill consolidates one member (`rive-interactive`). Its API surface,
patterns, and bundled files are preserved here; the conflicts that existed
between its sections are resolved in "Conflict resolutions" as explicit decision
rules.

---

## When to use

- An animated component has **states** with transitions (idle → hover → pressed,
  connected → syncing → error, walking → running → jumping).
- A **designer builds the motion** and the developer must drive it from code —
  you want the art out of the codebase and the logic out of the art file.
- The animation must **reflect live application data**: a dashboard gauge bound
  to a stock price, a profile avatar bound to a score and theme color, a
  character whose name and stats come from the API.
- The animation must **talk back**: a rating widget that emits the star count
  the user picked, a tutorial mascot that fires "finished" when its clip ends.
- UI that feels **game-like**: controllable characters, interactive
  illustrations, playful onboarding, rigged mascots that respond to input.
- Animation needs to stay **small**: Rive is vector-based, so a complex
  interactive scene ships in a fraction of an equivalent sprite sheet or video.

**When NOT to use this skill:**

- The animation just **plays**, loops, or responds to a single hover — use CSS
  `@keyframes`/`transition`, or a pre-built component from
  **`animated-ui-components`**.
- The motion is **authored in code** (choreographed timelines, gesture/spring
  physics, scroll-scrubbed storytelling) — use **`web-animation-lib`**, which
  owns GSAP, Anime.js, Motion/Framer Motion, React Spring, AOS, Locomotive.
- The asset is a **designer's After Effects timeline** (`.json` / `.lottie`) with
  no interactivity — **`web-animation-lib`** Mode 6 (Lottie). Lottie has no state
  machines; that difference is the entire reason this skill exists.
- You need a **real 3D scene** (meshes, lighting, camera) — that is
  Three.js / React Three Fiber territory (`3d-web-architecture` and friends).
  Rive is 2D vector, even when it fakes depth.
- Route/layout transitions — **`page-transitions`**.

---

## Core model

Four primitives compose. Everything in this skill is one of them.

1. **State machine** — states + transitions between them, authored in the Rive
   editor. The runtime activates it by name.
2. **Inputs** — variables the state machine reads to choose transitions:
   - **Boolean** — `isHovered`, `isActive` → set `input.value = true`
   - **Number** — `progress`, `volume` → set `input.value = 50`
   - **Trigger** — one-shot pulse (`submit`, `respawn`) → call `input.fire()`
3. **ViewModel** — a data model attached to the animation. Properties are
   **string**, **number**, **color**, **enum**, or **trigger**. Two-way: code
   writes them, animation reads them, and animation can write back.
4. **Events** — messages the animation emits to code at runtime
   (`RiveEventType.General`, `RiveEventType.OpenUrl`), carrying a name and a
   bag of properties.

The split to remember: **inputs steer the state machine; ViewModels carry data.**
They are not interchangeable — see Conflict C3.

---

## Modes

Pick by what the animation needs. Each later mode assumes the earlier ones are
not enough.

### Mode 1 — Declarative playback (no interactivity)

Use when the animation only needs to render and play. Cheapest mental model;
no hooks, no binding.

```jsx
import Rive from 'rive-react';

export default function SimpleAnimation() {
  return (
    <Rive
      src="animation.riv"
      artboard="Main"
      animations="idle"
      layout={{ fit: 'contain', alignment: 'center' }}
      style={{ width: '400px', height: '400px' }}
    />
  );
}
```

If you never progress past Mode 1, honestly evaluate whether
`web-animation-lib` Mode 6 (Lottie) or plain CSS would do — you may not need
Rive's runtime at all.

### Mode 2 — State machine input control

Use when interaction changes which animation state is active, but no
application data needs to flow in.

```jsx
import { useRive, useStateMachineInput } from 'rive-react';

export default function InteractiveButton() {
  const { rive, RiveComponent } = useRive({
    src: 'button.riv',
    stateMachines: 'Button State Machine',
    autoplay: true,
  });

  const hoverInput = useStateMachineInput(
    rive,
    'Button State Machine',
    'isHovered',
    false,
  );

  // Trigger input: do NOT pass a boolean initial value (Conflict C2)
  const clickInput = useStateMachineInput(
    rive,
    'Button State Machine',
    'onSubmit',
  );

  return (
    <div
      onMouseEnter={() => hoverInput && (hoverInput.value = true)}
      onMouseLeave={() => hoverInput && (hoverInput.value = false)}
      onClick={() => clickInput && clickInput.fire()}
      style={{ cursor: 'pointer' }}
    >
      <RiveComponent style={{ width: '200px', height: '100px' }} />
    </div>
  );
}
```

Input access by type:

| Type | Set | Read |
|---|---|---|
| Boolean | `input.value = true` | `input.value` |
| Number | `input.value = 50` | `input.value` |
| Trigger | `input.fire()` | n/a (one-shot) |

**Always null-check the input before using it.** `useStateMachineInput` returns
`null` until the file has loaded, and permanently `null` if the name does not
match the editor exactly. Every pattern in this skill guards with
`input && ...` — keep that habit.

### Mode 3 — ViewModel data binding

Use when the animation must reflect application data. This is Rive's
differentiator; no other web-animation primitive here does it.

```jsx
import {
  useRive, useViewModel, useViewModelInstance,
  useViewModelInstanceString, useViewModelInstanceNumber,
} from 'rive-react';
import { useEffect, useState } from 'react';

export default function Dashboard() {
  const [stockPrice, setStockPrice] = useState(150.0);

  const { rive, RiveComponent } = useRive({
    src: 'dashboard.riv',
    autoplay: true,
    autoBind: false, // manual binding — see Conflict C1 for when to use either
  });

  const viewModel = useViewModel(rive, { name: 'Dashboard' });
  const viewModelInstance = useViewModelInstance(viewModel, { rive });

  const { setValue: setTitle } = useViewModelInstanceString('title', viewModelInstance);
  const { setValue: setPrice } = useViewModelInstanceNumber('stockPrice', viewModelInstance);

  useEffect(() => {
    if (setTitle) setTitle('Stock Dashboard');
  }, [setTitle]);

  useEffect(() => {
    if (setPrice) setPrice(stockPrice);
  }, [setPrice, stockPrice]);

  useEffect(() => {
    const interval = setInterval(() => {
      setStockPrice((prev) => prev + (Math.random() - 0.5) * 10);
    }, 1000);
    return () => clearInterval(interval);
  }, []);

  return <RiveComponent style={{ width: '800px', height: '600px' }} />;
}
```

Property hooks, by type:

| Property | Hook | Value form |
|---|---|---|
| Text | `useViewModelInstanceString(name, instance)` | JS string |
| Number | `useViewModelInstanceNumber(name, instance)` | JS number |
| Color | `useViewModelInstanceColor(name, instance)` | **number**, e.g. `0xff6b6b` (Conflict C4) |
| Enum | `useViewModelInstanceEnum(name, instance)` | one of the predefined options |
| Trigger | `useViewModelInstanceTrigger(name, instance)` | call `trigger()` |

Multi-property update — coalesce writes into one effect so a single data change
produces one coherent animation frame:

```jsx
useEffect(() => {
  if (user && setName && setScore && setColor) {
    setName(user.name);
    setScore(user.score);
    // Colors cross the API boundary as numbers, never hex strings.
    setColor(parseInt(user.color.substring(1), 16));
  }
}, [user, setName, setScore, setColor]);
```

### Mode 4 — Event-driven (animation → code)

Use when the animation must inform the app: user picks a rating, a character
finishes a emote, a banner wants to open a URL.

```jsx
import { useRive, EventType, RiveEventType } from 'rive-react';
import { useEffect } from 'react';

export default function InteractiveRating() {
  const { rive, RiveComponent } = useRive({
    src: 'rating.riv',
    stateMachines: 'State Machine 1',
    autoplay: true,
    automaticallyHandleEvents: true, // required — see Conflict C5
  });

  useEffect(() => {
    if (!rive) return;

    const onRiveEvent = (event) => {
      const eventData = event.data;

      if (eventData.type === RiveEventType.General) {
        const rating = eventData.properties.rating;
        const message = eventData.properties.message;

        if (rating >= 4) {
          alert(`Thanks for ${rating} stars: ${message}`);
        }
      }
    };

    rive.on(EventType.RiveEvent, onRiveEvent);

    return () => {
      rive.off(EventType.RiveEvent, onRiveEvent);
    };
  }, [rive]);

  return <RiveComponent style={{ width: '400px', height: '300px' }} />;
}
```

Lifecycle events available on the `rive` instance: `Load`, `Play`, `Pause`,
`Stop`, `Loop`, `Draw`, and `RiveEvent` (custom). Subscribe in `useEffect` and
**always unsubscribe in the cleanup** — the pattern above is not optional
structure, a leaked listener on a re-rendered canvas is a real bug.

### Mode 5 — Host integration

Use when Rive is one layer inside a larger experience: scroll-triggered,
container-animated, preloaded, or externally controlled.

**Compose with a host animation library** (owned by `web-animation-lib`) —
animate the *container* with Motion while Rive owns the interactive *content*:

```jsx
import { motion } from 'framer-motion';
import Rive from 'rive-react';

export default function AnimatedCard() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ scale: 1.05 }}
    >
      <Rive
        src="card.riv"
        stateMachines="Card State Machine"
        style={{ width: '300px', height: '400px' }}
      />
    </motion.div>
  );
}
```

**Drive Rive from a scroll trigger** — the scroll system owns progress, Rive
owns the reaction:

```jsx
import { useRive, useStateMachineInput } from 'rive-react';
import { useEffect, useRef } from 'react';
import gsap from 'gsap';
import ScrollTrigger from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);

export default function ScrollRive() {
  const containerRef = useRef();
  const { rive, RiveComponent } = useRive({
    src: 'scroll-animation.riv',
    stateMachines: 'State Machine 1',
    autoplay: true,
  });

  const trigger = useStateMachineInput(rive, 'State Machine 1', 'trigger');

  useEffect(() => {
    if (!trigger) return;

    const st = ScrollTrigger.create({
      trigger: containerRef.current,
      start: 'top center',
      onEnter: () => trigger.fire(),
    });

    return () => st.kill(); // scroll listeners leak harder than Rive listeners
  }, [trigger]);

  return (
    <div ref={containerRef}>
      <RiveComponent style={{ width: '100%', height: '600px' }} />
    </div>
  );
}
```

**Preload large files** before first paint:

```jsx
import { useRiveFile, useRive } from 'rive-react';

export default function PreloadedAnimation() {
  const { riveFile, status } = useRiveFile({ src: 'large-animation.riv' });

  const { RiveComponent } = useRive({
    riveFile: riveFile,
    artboard: 'Main',
    autoplay: true,
  });

  if (status === 'loading') return <div>Loading animation...</div>;
  if (status === 'failed') return <div>Failed to load animation</div>;

  return <RiveComponent style={{ width: '600px', height: '400px' }} />;
}
```

**Expose imperative control** to a parent via ref — the parent commands, the
child owns the Rive lifecycle:

```jsx
import {
  useRive, useViewModel, useViewModelInstance,
  useViewModelInstanceTrigger,
} from 'rive-react';
import { useImperativeHandle, forwardRef, useRef } from 'react';

const AnimatedComponent = forwardRef((props, ref) => {
  const { rive, RiveComponent } = useRive({
    src: 'logo.riv',
    autoplay: true,
    autoBind: false,
  });

  const viewModel = useViewModel(rive, { useDefault: true });
  const viewModelInstance = useViewModelInstance(viewModel, { rive });

  const { trigger: spinTrigger } = useViewModelInstanceTrigger(
    'triggerSpin',
    viewModelInstance,
  );

  useImperativeHandle(ref, () => ({
    spin: () => spinTrigger && spinTrigger(),
    pause: () => rive && rive.pause(),
    play: () => rive && rive.play(),
  }));

  return <RiveComponent style={{ width: '200px', height: '200px' }} />;
});

export default function App() {
  const animationRef = useRef();

  return (
    <div>
      <AnimatedComponent ref={animationRef} />
      <button onClick={() => animationRef.current?.spin()}>Spin</button>
      <button onClick={() => animationRef.current?.pause()}>Pause</button>
    </div>
  );
});
```

**Dynamic animation switching** (swap timelines, keep one file):

```jsx
const [animation, setAnimation] = useState('idle');

const { RiveComponent } = useRive({
  src: 'character.riv',
  animations: animation,
  autoplay: true,
});

<button onClick={() => setAnimation('walk')}>Walk</button>
```

**Multiple state machines at once:**

```jsx
const { rive, RiveComponent } = useRive({
  src: 'animation.riv',
  stateMachines: ['State Machine 1', 'State Machine 2'],
  autoplay: true,
});
```

---

## Step-by-step procedure

Follow in order. Steps 0 and 1 are the ones people skip and then debug for an
hour.

**Step 0 — Confirm this is the right tool.**
Does the animation need state, inputs, or two-way data? If yes, continue. If it
only plays or responds to one hover, use CSS / `animated-ui-components` /
`web-animation-lib` instead and stop here.

**Step 1 — Verify the current package name (do this first, every project).**
Rive's JavaScript runtime has been re-scoped and renamed over time, and the
member's examples import from `rive-react`. Before installing, confirm which
package is current on npm (`rive-react` vs `@rive-app/react-canvas` vs
`@rive-app/react-webgl`) and which renderer your target supports — the
ViewModel features in Mode 3 depend on the renderer. Then install:

```bash
npm install rive-react   # or the current @rive-app/* package per npm
```

The hook names and signatures in this skill (`useRive`, `useStateMachineInput`,
`useViewModel*`, `useRiveFile`) are stable across those packages; usually only
the import path changes. See "Confidence & unverified claims".

**Step 2 — Read the `.riv` file's contract.**
Open the file in the Rive editor (or ask the designer) and record, exactly:
artboard name, state machine name(s), every input name + type, every ViewModel
name and property name + type, and every custom event name + properties. These
names are **string literals in your code** — a typo is a silent `null`, not an
error. Put them in one constants file so renames are caught in one place.

**Step 3 — Choose the mode.**
Decision rules, in order:
- No interactivity, no data → **Mode 1**
- Interaction changes animation state, no app data → **Mode 2**
- App data must drive the animation → **Mode 3**
- Animation must notify the app → **Mode 4**
- Rive is one layer in a scroll/page/gesture experience → **Mode 5**
Modes compose; a rating widget that both reflects data and emits events is
Mode 3 + Mode 4.

**Step 4 — Set the binding strategy.**
Decide `autoBind` deliberately — this is Conflict C1, and getting it wrong is
the single most common Rive bug. Write the chosen value and the reason in a
comment next to the `useRive` call.

**Step 5 — Implement the component.**
Use the mode's pattern above as the skeleton. Reference files in this skill for
boilerplate:
- `scripts/component_generator.py` — prints a Mode 2 skeleton
- `scripts/viewmodel_builder.py` — prints a Mode 3 skeleton
- `references/api_reference.md` — full hook and option reference
- `assets/README.md` — copy-paste quick-start

**Step 6 — Guard every binding.**
Every input and setter can be `null` while loading. Null-check before use, and
render a fallback while `rive` is not ready:

```jsx
const { rive, RiveComponent } = useRive({ src: 'animation.riv', autoplay: true });

if (!rive) {
  return <div>Loading animation...</div>;
}

return <RiveComponent />;
```

**Step 7 — Clean up.**
Unsubscribe every `rive.on(...)` in its effect cleanup. Kill any host
`ScrollTrigger` you created. Call `rive.cleanup()` when a canvas unmounts
permanently (route-level unmount, not re-render).

**Step 8 — Optimize only if there is a measured problem.**
- `useOffscreenRenderer={true}` for better render performance.
- Preload critical files with `useRiveFile` at app init.
- `shouldResizeCanvasToContainer={false}` when the container is a fixed size —
  disables a resize observer you do not need.
- `automaticallyHandleEvents={false}` **only** if you consume no custom events
  (Conflict C5).
- In the Rive editor: keep artboards small, prefer vectors over raster images,
  minimize bones in skeletal rigs, keep state machines as simple as the design
  allows.

**Step 9 — Verify behavior.**
Load the page, confirm the intended state reacts to its input, confirm data
bound properties update when the source data changes, confirm events fire and
unsubscribe on unmount, and confirm the canvas cleans up (no console errors, no
orphaned RAF/listeners) when navigating away.

---

## Conflict resolutions

These are real contradictions found inside the consolidated member. Each is
settled with an explicit rule — follow the rule, do not reintroduce the
contradiction.

**C1 — `autoBind`: feature or footgun?**
The API reference documents `autoBind` (default `true`) as a supported
auto-binding feature; the pitfalls section frames the default as broken and
demands `autoBind: false`. Both are half right.

> **Rule:** use `autoBind: true` (or omit it) when you only touch the **default
> ViewModel instance** — the runtime binds it for you. Use `autoBind: false`
> when you need **named or multiple instances**, or when you must control
> update timing yourself (then call `useViewModel` / `useViewModelInstance` /
> the property hooks explicitly). Never mix: a manually bound property on an
> auto-bound instance double-binds and the last write wins unpredictably.

**C2 — Trigger input declared with a boolean initial value.**
The member's interactive-button example declares
`useStateMachineInput(rive, sm, 'isClicked', false)` and then calls
`clickInput.fire()`. If `isClicked` is boolean, `.fire()` does not exist; if it
is a trigger, the `false` initial value is meaningless.

> **Rule:** for **boolean/number** inputs pass the initial value and write
> `input.value`. For **trigger** inputs omit the initial-value argument entirely
> and call `input.fire()`. The two are different input types and are not
> interchangeable.

**C3 — Two places to fire a trigger: state machine input or ViewModel?**
`useStateMachineInput(...).fire()` and `useViewModelInstanceTrigger(...)()` both
pulse an animation. They are complementary, not redundant.

> **Rule:** use a **state machine trigger** when the pulse drives a *transition*
> (press → recoil). Use a **ViewModel trigger** when the pulse is a *message on
> the data model* (submit the form this ViewModel represents), or when code must
> also *listen* for it (`onTrigger`). If both descriptions fit, it is a state
> machine trigger.

**C4 — Colors: hex string or number?**
The concepts section says color properties are "hex values"; the API reference
and examples require a number (`0xff6b6b`, `parseInt(hex, 16)`).

> **Rule:** at the API boundary a color is **always a number**. Convert hex
> strings from your data layer (`parseInt(s.substring(1), 16)`) at the binding
> site, never inside the animation. Omit the `#`.

**C5 — "Disable automatic event handling" as a performance tip vs. "enable it,
it is required for events."**
The performance section recommends `automaticallyHandleEvents={false}`; the
pitfalls section says `true` is required for events to fire.

> **Rule:** `automaticallyHandleEvents` defaults to **off** and must be **on**
> whenever you consume custom Rive events (Mode 4). Turn it off **only** if you
> consume no events — the saving is one listener, not frames, so it is a
> micro-optimization, never a default.

**C6 — Bundled assets that do not exist.**
The member advertises `starter_rive/` and `examples/` directories. They are not
in the bundle; `assets/` contains only `README.md`.

> **Rule:** this skill references only files that ship: `assets/README.md`,
> `references/api_reference.md`, `scripts/component_generator.py`,
> `scripts/viewmodel_builder.py`. Do not instruct anyone to open directories
> that are absent.

**C7 — Stale sibling skill names.**
The member points at `lottie-animations`, `motion-framer`, `gsap-scrolltrigger`,
and `spline-interactive`. Those are pre-consolidation names and now contradict
the merged skill set.

> **Rule:** route to `web-animation-lib` (owns GSAP, Anime.js, Motion, React
> Spring, AOS, Locomotive, **Lottie**, lightweight pseudo-3D),
> `animated-ui-components` (pre-built components), `page-transitions`, and the
> Three.js / R3F skills for 3D. Never cite the old names.

**C8 — Scripts described as interactive when they are not.**
Both bundled scripts are documented as "Interactive mode" but simply print a
static template.

> **Rule:** treat them as template emitters. Run `./scripts/component_generator.py`
> for a Mode 2 skeleton and `./scripts/viewmodel_builder.py` for a Mode 3
> skeleton, then edit the names and types from Step 2's contract. They take no
> arguments and ask no questions.

---

## Sibling boundaries

- **`web-animation-lib`** owns *code-authored* web animation and the animation
  *libraries*: GSAP, Anime.js, Motion/Framer Motion, React Spring, AOS,
  Locomotive Scroll, Lottie/dotLottie, lightweight pseudo-3D. It owns
  **Lottie** specifically — Rive is not a drop-in Lottie replacement and this
  skill must not imply it owns Lottie. Lottie plays a designer's timeline; Rive
  adds state machines and two-way data on top of a designer's timeline.
- **`animated-ui-components`** owns pre-built animated React components (Magic
  UI, React Bits) — reach for a component before authoring motion. This skill is
  explicitly *not* interchangeable with those, per that skill's own boundary.
- **`page-transitions`** owns route and layout transitions.
- **Three.js / React Three Fiber skills** own real 3D scenes. Rive is 2D vector;
  if a mesh, light, or camera is load-bearing, this is the wrong skill.
- **This skill** owns *designer-authored, runtime-driven* interactive 2D vector
  animation: state machines, inputs, ViewModel binding, custom events.

The `@rive-app` Rive-vs-Lottie decision is the one most often gotten wrong:
**animation must react to input or reflect live data → Rive (here). Animation
just plays a designer's timeline → Lottie (`web-animation-lib` Mode 6).**

---

## Output format

When producing work with this skill, deliver:

1. **The `.riv` contract** (Step 2) as a small documented list or constants
   module — artboard, state machines, inputs, ViewModel properties, events —
   with types. This is the interface between design and code.
2. **The component(s)**, one per mode used, each following its mode's pattern,
   with `autoBind` and its rationale commented.
3. **A fallback / loading state** for every canvas (Step 6).
4. **Cleanup** for every listener and host animation (Steps 7).
5. **A short integration note** naming the mode(s) chosen and the sibling skills
   composed with (e.g. "Mode 5: Motion animates the container, Mode 2 drives
   the state machine, ScrollTrigger owned by `web-animation-lib`").

Do not output a `.riv` file or Rive-editor instructions as code — the asset is
authored in the editor; this skill only integrates it.

---

## Performance budget

Rive is vector and usually small, but interactive runtimes still cost. Keep to:

- Null-check and loading-fallback every canvas.
- `useOffscreenRenderer` where supported.
- Preload above-the-fold files; lazy-load the rest.
- Disable `shouldResizeCanvasToContainer` for fixed-size containers.
- Keep artboards lean in the editor; complexity there is runtime cost here.
- One canvas doing real work beats several canvases fighting for the frame
  budget — if a page has many Rive instances, reconsider whether all of them
  need to be live.

---

## Resources

- Rive docs — <https://rive.app/docs>
- Rive state machine guide — <https://rive.app/docs/state-machine>
- Rive community / files — <https://rive.app/community>
- React Rive source — <https://github.com/rive-app/rive-react>

(The member also listed a "web editor" URL that duplicated the community link;
it is dropped here as unverifiable rather than asserted.)

---

## Confidence & unverified claims

**Medium confidence overall.** The conceptual model (state machines, inputs,
ViewModels, events) and the patterns are internally coherent and match the
bundled reference material. The specific claims below are **not** verified
against live upstream sources, so treat them as "confirm before relying on
them", not as settled fact:

- **Package currency — LOW confidence, flagged in Step 1.** The examples import
  from `rive-react`. Rive's JS runtime has been re-scoped to `@rive-app/*` with
  a Canvas renderer and a WebGL renderer at different points, and package
  deprecations in this ecosystem are frequent. An attempted live lookup
  returned no results, so this skill takes no position on which package is
  current — **check npm before installing** and update the import path only.
  Hook names and signatures are expected to carry across; that expectation is
  itself unverified.
- **Renderer-dependent ViewModel support — LOW confidence.** Mode 3's
  completeness may depend on which renderer the installed package uses. Verify
  against the package README before building a Mode 3-heavy feature on a
  constrained target.
- **Default values (`autoBind: true`, `autoplay: true`, `automaticallyHandleEvents`
  off) — MEDIUM confidence.** Taken from the bundled API reference. They match
  the member's own pitfalls (which is why Conflict C1 exists), but defaults can
  differ between package versions — this is the reason Step 4 asks you to set
  `autoBind` explicitly rather than rely on the default.
- **External URLs — MEDIUM confidence.** The four listed above are
  long-standing and consistent across the member's own files; not
  independently re-checked.
- **Everything in "Conflict resolutions" — HIGH confidence** as *decisions*:
  they settle real internal contradictions in the source material using rules
  that are operationally executable regardless of package version.
