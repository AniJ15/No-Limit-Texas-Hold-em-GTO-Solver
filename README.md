# Heads-Up No-Limit Texas Hold'em GTO Solver

A full-stack technical workbench for approximate heads-up No-Limit Texas Hold'em solving. The backend combines Monte Carlo equity/EV estimation with an abstraction-based CFR+ loop; the frontend presents a dark quant-style dashboard for scenario construction, strategy frequencies, EVs, regrets, convergence, return samples, and a 13x13 villain range matrix.

This is intentionally an approximate simulation project, not a production-grade full-game NLHE equilibrium solver.

## Features

- Heads-up only: Hero and Villain.
- Card parsing, 52-card deck generation, and 5/6/7-card hand evaluation.
- Optional range parser for notation such as `22+`, `99-JJ`, `A2s+`, `ATo+`, `QJs`, and exact combos like `AhKh`.
- Villain range inference from position, street, stack depth, blinds, and action history when no range is supplied.
- Blocker-aware villain combo expansion for explicit and inferred ranges.
- Monte Carlo equity, win/tie/loss frequency, action EV, confidence intervals, and sampled return distributions.
- Approximate CFR+ solver with positive regret clipping, average strategy accumulation, convergence history, regret table, and exploitability proxy.
- Abstractions for hand strength, board texture, pot size, SPR, and action history.
- React/Vite dashboard with Recharts visualizations and a demo scenario button.

## Backend

Install Python dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Run the API:

```bash
python3 -m uvicorn app.main:app --reload --port 8000
```

API endpoints:

- `GET /api/health`
- `POST /api/equity`
- `POST /api/ev`
- `POST /api/solve`

Run tests:

```bash
python3 -m pytest app/tests
```

## Frontend

Install Node dependencies:

```bash
npm install
```

Run the dashboard:

```bash
npm run dev
```

Open the Vite URL shown in the terminal. The Vite dev server proxies `/api` to `http://127.0.0.1:8000`.

## Demo Scenario

The dashboard includes the requested demo:

- Hero: `Ah Kh`
- Villain range: inferred from the action history and position
- Board: `Qh 7h 2c`
- Position: Button
- Pot: `6.5 BB`
- Effective stack: `100 BB`
- Actions: `check`, `bet 33% pot`, `bet 75% pot`, `all-in`
- Iterations: `1000`
- Rollouts: `5000`

With the current abstraction, the demo usually produces a frequent small bet, meaningful 75% pot betting, a non-trivial check frequency, and a very low deep-stack all-in frequency.

## Range Inference

You do not need to enter a villain range in the dashboard. If `villain_range` is blank or omitted, the backend assigns an internal heads-up range based on the action so far:

- passive or no action keeps Villain wide,
- raises and 3-bets condense the range,
- 4-bets and all-ins use a tight value-heavy range,
- postflop aggression narrows the continuing range.

The inferred range, confidence level, and rationale are returned in the solver response and shown in the explanation panel.

## Solver Notes

The CFR+ layer is intentionally abstracted. Information sets encode position, street, hand equity bucket, board texture bucket, pot bucket, SPR bucket, and action history. Exact no-limit game solving is far larger than this project scope; this app is designed to expose the mechanics and diagnostics of an approximate solver while remaining fast enough for interactive local use.
