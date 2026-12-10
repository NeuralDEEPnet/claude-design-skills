# Research and inspiration sources

Use these as starting points, not authorities. Always verify current information and distinguish evidence from inspiration.

## Product and industrial design
- Core77 — industrial design practice, process, criticism, portfolios, and industry discussion.
- Designboom — broad contemporary design and architecture reference.
- Car Design News — transportation and automotive design reference.
- Red Dot Design Award — awarded work and published design criteria.
- iF Design Award — awarded work and published evaluation criteria.

## Digital product and interaction design
- Material Design by Google — interaction, accessibility, components, and platform patterns.
- Apple Human Interface Guidelines — platform behavior and interaction conventions.
- W3C/WAI — accessibility standards and guidance.
- Nielsen Norman Group — usability and UX research references.

## Research discipline

For every source, label the role it plays:

**Evidence** — data or documented behavior relevant to users or constraints.

**Reference** — an existing solution worth studying.

**Trend signal** — evidence of a growing aesthetic, behavior, technology, or market direction.

**Inspiration** — useful stimulus that should not be copied literally.

**Inference** — a reasoned conclusion by the agent that has not yet been validated.

A mood board full of attractive work is not user research.

## Internet research protocol

When web access is available:
1. Start from the brief and user questions, not broad browsing.
2. Search across direct competitors, adjacent categories, and outside-category inspiration.
3. Prefer primary sources for factual claims.
4. Record publication dates for time-sensitive material.
5. Capture contradictions, not just confirming evidence.
6. Stop when additional sources are repeating the same signal.
7. Turn research into design implications.

When web access is unavailable, state assumptions and create a research plan rather than fabricating findings.


## House style evidence

- **[evidence]** neuraldeep.net, observed 2026-11-05 (Wix site). Colour tokens: ink `#171A1C` (rgb 23,26,28), paper `#F4EFE6` (244,239,230), mid grey `#868581`, dark grey `#4E4F4F`, sky `#BDE9FB`, blush `#EAE0DA`, sage `#D0E0CD`. Type: Avenir LT 85 Heavy for headings (36–60 px), Helvetica Light 17 px body, line-height 1.4. Copy: "AI design agents. Ideas into reality."; one call to action per view ("Book a free call").
- **[opinion]** Owner's description of the intended philosophy: "lean and clean, fresh".
- **[inference]** The principles, anti-principles, starter accent (`#16607D`), status colours and dark theme in `house-style.md` are the studio's derivation from the above, checked for WCAG 2.x contrast; they are not a published brand manual.


## Public skill landscape (surveyed 2026-12-10)

What exists, so the studio adds what is missing rather than duplicating. [evidence] from the repositories' own READMEs and SKILL.md files on the date; star counts approximate.

- Official catalogs (anthropics/skills, anthropics/claude-plugins-official, vercel-labs/agent-skills, openai/plugins, huggingface/skills, skills.sh) carry UI and web design skills and no robotics, 3D, motion or industrial-design skills.
- Design: plugin87/ux-ui-agent-skills (scripted accessibility gates, DTCG tokens), figma/community-resources agent skills (33 over the Figma MCP, including WCAG/APCA audits and token import/export), Abhinavbwj's computational-design skills (Grasshopper, Dynamo, robotic fabrication). Industrial and product design remains prompt text in tiny repositories.
- Robotics: isaac-sim/IsaacSim and isaac-sim/IsaacLab ship skills for URDF/MJCF to USD conversion, RL training and domain randomisation; NVIDIA/skills covers physical-AI workflows (GR00T, Jetson, Cosmos); google-deepmind/mujoco ships spec-editing skills; rerun-io/rerun ships robot-model visualisation; community packs (arpitg1304/robotics-agent-skills, dbwls99706/ros2-engineering-skills, enesbirlik/claude-code-robotics, OpenRAL) cover ROS 2 mechanics, validators and safety rules.
- Gaps the studio's skills fill: product and industrial design joined to the robot description (CAD to URDF with mass, inertia, collision and limit checks); human-robot interaction and safety as design inputs with the standards named; a receipt-style handoff that separates simulated from measured from assumed.
- The studio's skills point to the vendor packs for tool mechanics and do not reproduce them.

## Robotics evidence

The versions, prices, standards and HRI findings used by `robot-design` and `robot-software` are in `skills/robot-design/references/stack-2026.md`, each line dated and tagged [evidence] or [inference]. Biomechanical contact limits from ISO/TS 15066 and ISO 10218:2025 are deliberately not reproduced; cite them from a licensed copy.
