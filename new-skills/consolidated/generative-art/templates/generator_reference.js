/* =====================================================================
   GENERATOR REFERENCE — p5.js code-structure principles
   =====================================================================
   This file is a REFERENCE for how to organise a generative algorithm.
   It is NOT a pattern menu and NOT an output. Final algorithms are always
   embedded INLINE inside the HTML artifact (never shipped as a .js file).

   What to study here:
     * the params object contract (seed always first)
     * seeded randomness applied in exactly one place
     * classes that own their own state and drawing
     * the render-mode switch (noLoop static vs animated accumulation)
     * deterministic rebuild: same seed + same params => identical pixels
   ===================================================================== */

/* ---------- 1. Parameters: qualities of the system, not pattern names ----
   Ask "what can be adjusted about THIS system?", then declare each as a
   quantity / scale / probability / ratio / angle / threshold.            */
const PARAMS = {
  seed: 12345,        // ALWAYS first. Reproducibility depends on it.
  particleCount: 900, // quantity  — how many agents?
  noiseScale: 0.004,  // scale     — how coarse is the field?
  stepSize: 1.3,      // scale     — how far per frame?
  flowTwist: 2.0,     // ratio     — how many turns across the field?
  fadeRate: 0.02,     // threshold — when does a trail decay?
  branchProb: 0.06    // probability — how likely per step?
};

/* ---------- 2. Seeded randomness: exactly one entry point --------------
   All determinism flows through applySeed(). Never call randomSeed /
   noiseSeed anywhere else, or slider edits silently break the seed.       */
function applySeed() {
  randomSeed(PARAMS.seed);
  noiseSeed(PARAMS.seed);
}

/* ---------- 3. Agents own their state and their rendering --------------
   Keep update() and draw() separate so a static mode can run the same
   logic without animation overhead.                                       */
class Agent {
  constructor() { this.reset(); }
  reset() {
    this.x = random(width);  this.y = random(height);
    this.px = this.x;        this.py = this.y;
    this.life = random(80, 240);
  }
  update() {
    let a = noise(this.x * PARAMS.noiseScale,
                  this.y * PARAMS.noiseScale) * TWO_PI * PARAMS.flowTwist;
    this.px = this.x; this.py = this.y;
    this.x += cos(a) * PARAMS.stepSize;
    this.y += sin(a) * PARAMS.stepSize;
    if (--this.life <= 0 ||
        this.x < 0 || this.x > width || this.y < 0 || this.y > height) {
      this.reset();
    }
  }
  draw(g) {                          // `g` = graphics target (canvas or tile)
    g.line(this.px, this.py, this.x, this.y);
  }
}

/* ---------- 4. Render modes ------------------------------------------
   STATIC    — the whole piece is drawn once, then noLoop(). For works
               that converge (relaxation, packing, recursion).
   ANIMATED  — agents accumulate trails every frame. For fields, flows
               and interference. Pause-friendly, never busy-loops.        */
let agents = [];

function build() {
  applySeed();
  agents = [];
  for (let i = 0; i < PARAMS.particleCount; i++) agents.push(new Agent());
}

function setup() {
  createCanvas(1200, 1200);
  build();
  // STATIC mode only: renderOnce(); noLoop();
}

function draw() {                       // ANIMATED mode
  for (const a of agents) { a.update(); a.draw(this); }
}

function renderOnce() {                  // STATIC mode
  for (const a of agents) { a.update(); a.draw(this); }
}

/* ---------- 5. Determinism contract ----------------------------------
   Before shipping, verify: reload the page with the same seed and params;
   the rendered frame must be pixel-identical. Any UI handler that mutates
   a parameter must call build() (or renderOnce() in static mode) rather
   than editing agent state in place.                                     */

/* ---------- 6. Craftsmanship checklist --------------------------------
   [ ] Palette is hand-chosen and harmonious — no raw random RGB.
   [ ] One clear visual hierarchy: a dominant field, a secondary texture,
       a focal accent.
   [ ] Parameters are each legible in the output: move a slider, see the
       piece change. A slider that changes nothing is a bug.
   [ ] Same seed reproduces the identical image (verified).
   [ ] Frame rate holds near 60fps when animated (profile before shipping).
   [ ] The conceptual seed (see SKILL.md "Conceptual Seed") is present but
       not announced.
   ===================================================================== */
