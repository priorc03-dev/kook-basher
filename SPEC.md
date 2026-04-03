# Kook Basher — Game Specification

## Concept

A retro pixel-art 2D sidescroller where you play as a surfer riding an endless wave from left to right. Survive locals, punch kooks for points, and pull tricks at the lip for combos. The wave gets faster and more crowded the longer you survive.

---

## Core Gameplay Loop

1. Wave spawns, surfer drops in
2. Player rides right, managing vertical position on the wave face
3. NPCs spawn from the right edge and move toward the player
4. Player punches kooks (points) and avoids locals (game over)
5. Player rides up to the lip to trick (bonus points)
6. Wave closes out — score tallied, next wave begins

---

## Player Mechanics

### Movement
- **Horizontal**: Automatic scroll (player is locked ~30% from left edge, wave moves under them)
- **Vertical**: Player moves up/down the wave face freely
  - Top zone = lip (trick zone)
  - Middle zone = pocket (safe, fastest speed)
  - Bottom zone = flats/whitewater (slower, more dangerous wipeout risk)

### Actions
| Action | Input | Effect |
|--------|-------|--------|
| Move up/down | Arrow keys / WASD | Reposition on wave face |
| Punch | Spacebar / Z | Short-range melee forward, stuns/knocks out kooks |
| Trick | Up arrow at lip zone | Triggers trick animation, awards trick points |
| Duck | Down arrow | Dodge low attacks (locals crouching) |

### Health / Lives
- Player has 3 lives (surfboards shown as HP)
- Hitting a local = instant wipeout (lose 1 life)
- Getting wiped out 3 times = game over

---

## NPC Types

### Kooks
- Appearance: Goofy tourist surfer (neon rash guard, foamie board)
- Behavior: Ride toward player at moderate speed, erratic wobbling movement
- On punch: Flies off wave, score +100pts, combo multiplier ticks up
- On contact (no punch): Player gets slowed, loses small speed (no life lost)
- Variants:
  - **Beginner Kook** — slow, predictable
  - **SUP Kook** — large hitbox, takes 2 hits, +250pts
  - **Kook on a Longboard** — weaves side to side, +150pts

### Locals
- Appearance: Aggressive surfer, board shorts, scowl, aggressive lean
- Behavior: Charge directly at player, faster than kooks
- On contact: Instant wipeout (lose 1 life)
- Can be avoided by ducking or moving to a different zone
- **Cannot be punched** — player's fist bounces off, brief stun to player
- Variants:
  - **Standard Local** — straight charge
  - **Aggro Local** — tracks player's vertical position (harder to dodge)
  - **Pack Local** — comes in groups of 2–3

---

## Trick System

### How to Trigger
- Player must be in the **lip zone** (top ~20% of wave)
- Press trick button — surfer launches off lip

### Trick Types (random or cycling)
| Trick | Points | Difficulty |
|-------|--------|------------|
| Floater | +200 | Easy |
| Aerial | +400 | Medium |
| 360 Air | +600 | Hard (timed button press) |
| Alley Oop | +800 | Hard (two-button) |

### Trick Mechanics
- After triggering, a brief timing window appears (1–2 sec)
- Nailing the timing = full points + crowd cheer SFX
- Missing timing = partial points, awkward landing (brief slowdown)
- Bailing trick = wipeout risk (30% chance)

### Combo Multiplier
- Each consecutive kook punch or successful trick without wiping out increases the multiplier (1x → 2x → 3x → max 5x)
- Wipeout resets multiplier to 1x

---

## Wave Mechanics

- Wave scrolls left-to-right, player surfs the face
- Wave has 3 vertical zones:
  - **Lip** (top) — trick zone, exposed, risky
  - **Pocket** (middle) — optimal surf zone, fastest ride
  - **Flats** (bottom) — slowest, safe from locals but kooks cluster here
- Wave speed increases over time (difficulty ramp)
- Occasional **barrel section**: player must duck and hold position for bonus points (+500)
- Wave closes out after ~90 seconds — score screen, next wave begins

---

## Scoring

| Event | Points |
|-------|--------|
| Beginner Kook punch | 100 |
| Longboard Kook punch | 150 |
| SUP Kook punch (x2 hits) | 250 |
| Floater trick | 200 |
| Aerial trick | 400 |
| 360 Air | 600 |
| Alley Oop | 800 |
| Barrel survived | 500 |
| Wave completed | 300 |
| All × combo multiplier | up to 5x |

High score persisted locally. Top 10 leaderboard on title screen.

---

## Game Screens

1. **Title Screen** — Animated wave background, KOOK BASHER logo, hi-score table
2. **Drop-In** — Brief cinematic of surfer paddling and popping up, wave rises
3. **Gameplay** — Main game loop
4. **Wipeout Screen** — Surfer tumbles underwater, "WIPED OUT!" text
5. **Wave Complete** — Score tally, combo bonus, wave number
6. **Game Over** — Total score, hi-score check, initials entry if new record
7. **Pause** — Overlay, resume/quit options

---

## Visual Style

- 16-bit pixel art (SNES era aesthetic)
- Warm Pacific palette — deep blues, turquoise, sandy yellows, coral
- Parallax scrolling: distant headland → mid-ocean swells → wave face → foam
- Character sprites: ~48×64px, 4–8 animation frames each
- Wave: procedurally shaped tile-based scrolling background

---

## Audio

- Chiptune / SNES-style soundtrack (upbeat surf rock)
- SFX: punch impact, crowd cheer, wipeout splash, barrel whoosh, trick land
- Track changes each wave (3–4 music tracks rotating)

---

## Milestones

### Milestone 1 — Playable Prototype
**Goal:** Get something running you can actually surf

- [ ] Project scaffolding (choose engine: Phaser 3 / Pygame / Godot)
- [ ] Static wave background rendering with parallax layers
- [ ] Player sprite loads and moves up/down on wave
- [ ] Wave auto-scrolls (player moves right relative to world)
- [ ] Basic collision detection (player bounding box)
- [ ] Placeholder art (Kenney assets as stand-ins)

---

### Milestone 2 — NPCs & Combat
**Goal:** Core gameplay loop is functional

- [ ] Kook NPC spawns from right edge, moves left toward player
- [ ] Local NPC spawns, charges player
- [ ] Player punch action with hitbox
- [ ] Kook hit detection → fly-off animation → score increase
- [ ] Local contact → wipeout state → lose life
- [ ] Lives / HP system (3 lives)
- [ ] Game over trigger at 0 lives

---

### Milestone 3 — Tricks & Scoring
**Goal:** Full point system and tricks working

- [ ] Lip zone detection (top of wave)
- [ ] Trick trigger input + timing window
- [ ] 4 trick types with animations
- [ ] Trick success/fail states
- [ ] Combo multiplier logic
- [ ] Score display (HUD)
- [ ] Barrel section event

---

### Milestone 4 — Wave Structure & Progression
**Goal:** Waves feel like waves, game gets harder

- [ ] Wave timer (90 sec per wave)
- [ ] Wave close-out sequence
- [ ] Wave complete score screen
- [ ] Difficulty ramp (NPC speed, spawn rate over time)
- [ ] NPC variants (SUP Kook, Aggro Local, Pack Locals)
- [ ] Wave number counter

---

### Milestone 5 — Polish & Game Screens
**Goal:** Shippable game loop, all screens complete

- [ ] Title screen with animated background + hi-score table
- [ ] Drop-in cinematic
- [ ] Wipeout animation + screen
- [ ] Game over screen + initials entry
- [ ] Pause menu
- [ ] Custom pixel art sprites (replace Kenney placeholders)
- [ ] Custom wave tile set
- [ ] Full audio — music tracks + SFX

---

### Milestone 6 — Release Build
**Goal:** Packaged and playable

- [ ] Performance pass (stable 60fps)
- [ ] Local hi-score persistence
- [ ] Web build (itch.io deploy) and/or desktop executable
- [ ] Mobile touch controls (optional)
- [ ] Playtesting + balance pass (kook spawn rates, local speed, trick timing windows)

---

## Open Questions

- Engine: **Pygame** (Python desktop) ✓
- Infinite wave vs. fixed wave count structure?
- Multiplayer (local co-op second surfer) — future scope?
- Story mode vs. pure arcade?
