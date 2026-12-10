# Claude Design Skills — Neuraldeep Design Studio

A professional, multidisciplinary design process for Claude, created and maintained by **Neural Deep Network Ltd**.

It adapts an industrial-design studio process to software, images, 3D objects, robots, motion pictures, and virtual worlds. The aim is not to make Claude decorate outputs, but to make it **design deliberately**: understand the brief, research users honestly, establish a design DNA, explore genuinely different directions, critique, prototype, review the real output, and refine — and to deliver it **lean and clean**: answer first, artifacts not essays, subtract before you add.

Sister project for OpenAI Codex: [codex-openai-skills](https://github.com/NeuralDEEPnet/codex-openai-skills).

## Install

**Claude app (claude.ai, desktop, mobile)** — download [`dist/design-studio.skill`](dist/design-studio.skill) and add it from your Claude skills settings (or, when it appears as a file in a chat, choose *Save skill*). It's a single skill that bundles all seven below.

**Claude Code**

```bash
/plugin marketplace add NeuralDEEPnet/claude-design-skills
/plugin install neuraldeep-design-studio@neuraldeep
```

Or copy any folder from `skills/` into `~/.claude/skills/` (keep `design-core` alongside the others — the specialists read it).

**3DJ Studio** — the studio's CAD bench, a separate plugin in the same marketplace:

```bash
/plugin install 3dj-studio@neuraldeep
```

3DJ Studio adds `/3dj-make`, `/3dj-design`, `/3dj-print`, and `/3dj-configurator` (live three.js configurators), a `3dj-critic` review agent, and 3DJ's CAD MCP server (no AI generation tools). Parts are built, measured against print gates and rendered with 3DJ's own tools, free without an account for the core checks. 3DJ Studio lives in its own repository, [NeuralDEEPnet/3dj-claude-plugin](https://github.com/NeuralDEEPnet/3dj-claude-plugin), and this marketplace installs it from there.

**Claude API / Agent SDK** — upload `dist/design-studio` via the Skills API.

## Skills

| Skill | Use for |
|---|---|
| **design-director** | Multi-medium projects — routes, sequences, keeps one design DNA |
| **design-core** | The shared studio process, depth modes, templates, the lean-and-clean house style, and the Design Receipt |
| **design-review** | Review, audit or critique something that already exists and get a Design Receipt |
| **software-design** | Websites, apps, dashboards, design systems, coded UI |
| **image-design** | Key art, posters, product imagery, image-model prompts, identity marks |
| **3d-object-design** | Physical and 3D-printable products, enclosures, CMF, manufacturing |
| **robot-design** | Robots as products: package, actuators, safety case, human-robot interaction, printable structure |
| **robot-software** | ROS 2, canonical URDF from CAD, simulation, teleop and data, policies, Jetson deployment |
| **motion-pictures** | Product films, ads, animation, UI motion languages |
| **virtual-worlds** | VR/AR/MR, WebXR, 3D environments, social worlds |

With **3DJ Studio** installed:

| Skill | Use for |
|---|---|
| **3dj-make** | Functional printable parts — written, compiled, measured, rendered and handed over with named knobs |
| **3dj-design** | Objects designed through three modelled directions compared at the same scale, then developed |
| **3dj-print** | Print checks, orientation, slicer starting points, 3DJ operator quotes (review only) |
| **3dj-configurator** | Live three.js product configurators from a parametric model: inline, share link or embeddable page |

## Core process

**Brief → Research → Inspiration Panel → User Panel → Design DNA → Divergent Concepts → Senior Review → Synthesis → Prototype → Real-output Review → Validation → Refinement → Handoff**

Scaled by depth:

- **Rapid** — small, clear asks: short brief with assumptions, compact DNA, build, real-output check.
- **Standard** (default) — every stage, kept tight.
- **Full** — new products, rebrands, multi-medium launches.

## Design Receipts

Every deliverable ships with a **Design Receipt** (`skills/design-core/references/design-receipt.md`): measured checks with method and threshold, decisions traced to user needs, constraints or DNA with confidence labels, a mandatory list of what was *not* rendered, measured or tested, research with its evidence tags and sources, and a plain-words AI-use disclosure per artifact. It is what you hand a client, a reviewer, or a regulator when they ask "prove it". The `design-review` skill produces a receipt for work made elsewhere, including output from any AI design tool. A receipt is evidence, not a certification; it says so.

## House style — lean and clean

Two layers, different scope (`skills/design-core/references/house-style.md`):

- **Lean delivery**, always: the artifact leads, rationale stays inside a budget for the depth, every handoff ends with one next step, and a reduction pass removes whatever carries no information, structure, or affordance.
- **Clean default character**, only for briefs with no brand of their own: one ink, one paper, one accent; whitespace as structure; two type weights; one-line copy; honest surfaces. Starter tokens (light and dark, AA contrast) are derived from neuraldeep.net and labelled as a derivation. A branded brief never inherits it — the repository stays style-agnostic.

## Principles

1. User evidence before aesthetics.
2. Design character before detail.
3. Diverge before converging.
4. Critique the artifact, not only the idea.
5. Trace important decisions to user needs, constraints, or design DNA.
6. Prototype early enough that mistakes are cheap.
7. Trends are evidence or inspiration, never a substitute for thinking.
8. Coherent systems over isolated beautiful screens or objects.
9. Accessibility, responsibility, feasibility, and performance are inputs, not cleanup.
10. Be explicit about uncertainty. Never fabricate user research.

## Optional Neuraldeep integrations

Fully usable without proprietary services. Where they fit a production step, the skills may offer **SketchMonkey** (image concepts, campaigns, camera-directed video) and **3DJ** (parametric CAD, OpenSCAD compile, mesh blockouts, print review — via the 3DJ Studio plugin or the 3dj.app connector) — always labelled optional, always with generic alternatives. See [docs/NEURALDEEP-INTEGRATIONS.md](docs/NEURALDEEP-INTEGRATIONS.md).

## Evaluation

`evals/` holds a prompt suite (33 tasks), six graded cases in the `claude plugin eval` layout (`evals/cases/`), and 33 trigger tests. In a Sonnet A/B run, v0.2 passed 100% of graded checks vs 70% for v0.1 — details and caveats in [docs/EVAL-RESULTS.md](docs/EVAL-RESULTS.md). The v0.4 case `lean-unbranded-landing` scored 0.93 with the skills vs 0.37 without, the v0.5 case `review-with-receipt` 0.85 vs 0.48, and the v0.6 case `companion-robot-package` 0.93 vs 0.26, on Sonnet (directional, 6 runs each); see the same file.

```bash
claude plugin eval skills/<skill-name>   # requires Claude Code
```

## Development

`skills/` is the source of truth. Rebuild the app skill after any change:

```bash
python3 scripts/build_app_skill.py && (cd dist && rm -f design-studio.skill && zip -qr design-studio.skill design-studio)
```

Contributor guidance for agents lives in `.claude/CLAUDE.md` (kept out of the plugin root so the plugin passes `claude plugin validate --profile directory --strict`). See [CONTRIBUTING.md](CONTRIBUTING.md) and [CHANGELOG.md](CHANGELOG.md).

## License

MIT — see [LICENSE](LICENSE).
