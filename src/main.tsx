import React, { useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";
import { Activity, BrainCircuit, FlaskConical, Gauge, Play, RotateCcw } from "lucide-react";
import "./styles.css";

type Scenario = {
  hero_position: string;
  hero_hand: string[];
  board: string[];
  villain_range?: string;
  small_blind_bb: number;
  big_blind_bb: number;
  effective_stack_bb: number;
  pot_bb: number;
  street: string;
  action_history: string[];
  available_actions: string[];
  cfr_iterations: number;
  rollouts: number;
  seed: number;
};

type SolveResult = {
  recommended_strategy: Record<string, number>;
  ev_by_action: Record<string, { ev_bb: number; confidence_interval: number[]; assumed_fold_equity: number }>;
  best_pure_action: string;
  equity: {
    hero_equity: number;
    villain_equity: number;
    win_pct: number;
    tie_pct: number;
    loss_pct: number;
    confidence_interval: number[];
    villain_combos: number;
    sampled_returns: number[];
  };
  regret_table: Record<string, number>;
  convergence_history: Array<{
    iteration: number;
    average_ev: number;
    cumulative_regret: number;
    exploitability_proxy: number;
    strategy_stability: number;
  }>;
  return_histogram: number[];
  abstraction_summary: {
    information_set: string;
    hand_strength_bucket: string;
    board_texture_bucket: string;
    pot_bucket: string;
    spr_bucket: string;
    spr: number;
    villain_range_matrix: Record<string, number>;
    villain_range_assumption: {
      range: string;
      source: string;
      confidence: string;
      rationale: string;
    };
    blinds: {
      small_blind_bb: number;
      big_blind_bb: number;
    };
    note: string;
  };
  mixed_strategy_explanation: string;
};

const demo: Scenario = {
  hero_position: "Button",
  hero_hand: ["Ah", "Kh"],
  board: ["Qh", "7h", "2c"],
  villain_range: "",
  small_blind_bb: 0.5,
  big_blind_bb: 1,
  effective_stack_bb: 100,
  pot_bb: 6.5,
  street: "flop",
  action_history: ["Villain checks"],
  available_actions: ["check", "bet 33% pot", "bet 75% pot", "all-in"],
  cfr_iterations: 1000,
  rollouts: 5000,
  seed: 7
};

const ranks = "AKQJT98765432".split("");
const palette = ["#59d4c8", "#f7c948", "#ff8c5a", "#8ea7ff", "#e86aa7", "#7ee787"];

function percent(value: number) {
  return `${(value * 100).toFixed(1)}%`;
}

function numberInput(value: number, setValue: (value: number) => void, min = 0) {
  return <input type="number" min={min} value={value} onChange={(event) => setValue(Number(event.target.value))} />;
}

function App() {
  const [scenario, setScenario] = useState<Scenario>(demo);
  const [result, setResult] = useState<SolveResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const strategyData = useMemo(
    () =>
      result
        ? Object.entries(result.recommended_strategy).map(([action, frequency]) => ({
            action,
            frequency: Number((frequency * 100).toFixed(2))
          }))
        : [],
    [result]
  );

  const evData = useMemo(
    () =>
      result
        ? Object.entries(result.ev_by_action).map(([action, data]) => ({
            action,
            ev: Number(data.ev_bb.toFixed(3))
          }))
        : [],
    [result]
  );

  const returnHistogram = useMemo(() => {
    const samples = result?.equity.sampled_returns ?? [];
    return [
      { bucket: "loss", count: samples.filter((value) => value === 0).length },
      { bucket: "tie", count: samples.filter((value) => value === 0.5).length },
      { bucket: "win", count: samples.filter((value) => value === 1).length }
    ];
  }, [result]);

  async function solve() {
    setLoading(true);
    setError("");
    try {
      const response = await fetch("/api/solve", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(scenario)
      });
      if (!response.ok) {
        const body = await response.json();
        throw new Error(body.detail ?? "Solver request failed");
      }
      setResult(await response.json());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unexpected solver failure");
    } finally {
      setLoading(false);
    }
  }

  function patch(update: Partial<Scenario>) {
    setScenario((current) => ({ ...current, ...update }));
  }

  return (
    <main className="app">
      <header className="topbar">
        <div>
          <p className="eyebrow">Heads-Up No-Limit Texas Hold'em</p>
          <h1>GTO Solver Workbench</h1>
        </div>
        <div className="status-strip">
          <span><Activity size={16} /> CFR+</span>
          <span><FlaskConical size={16} /> Monte Carlo</span>
          <span><BrainCircuit size={16} /> Abstracted Infosets</span>
        </div>
      </header>

      <section className="layout">
        <aside className="panel builder">
          <div className="panel-title">
            <h2>Scenario Builder</h2>
            <button className="icon-button" title="Load demo scenario" onClick={() => patch(demo)}>
              <RotateCcw size={18} />
            </button>
          </div>

          <label>Hero cards<input value={scenario.hero_hand.join(" ")} onChange={(event) => patch({ hero_hand: event.target.value.split(/\s+/).filter(Boolean) })} /></label>
          <label>Board<input value={scenario.board.join(" ")} onChange={(event) => patch({ board: event.target.value.split(/\s+/).filter(Boolean) })} /></label>

          <div className="grid-two">
            <label>Position<select value={scenario.hero_position} onChange={(event) => patch({ hero_position: event.target.value })}><option>Button</option><option>Big Blind</option></select></label>
            <label>Street<select value={scenario.street} onChange={(event) => patch({ street: event.target.value })}><option>preflop</option><option>flop</option><option>turn</option><option>river</option></select></label>
            <label>Small blind{numberInput(scenario.small_blind_bb, (value) => patch({ small_blind_bb: value }), 0.01)}</label>
            <label>Big blind{numberInput(scenario.big_blind_bb, (value) => patch({ big_blind_bb: value }), 0.01)}</label>
            <label>Pot BB{numberInput(scenario.pot_bb, (value) => patch({ pot_bb: value }), 0.1)}</label>
            <label>Stack BB{numberInput(scenario.effective_stack_bb, (value) => patch({ effective_stack_bb: value }), 1)}</label>
            <label>Iterations{numberInput(scenario.cfr_iterations, (value) => patch({ cfr_iterations: value }), 10)}</label>
            <label>Rollouts{numberInput(scenario.rollouts, (value) => patch({ rollouts: value }), 100)}</label>
          </div>

          <label>Action history<input value={scenario.action_history.join(", ")} onChange={(event) => patch({ action_history: event.target.value.split(",").map((item) => item.trim()).filter(Boolean) })} /></label>
          <label>Available actions<input value={scenario.available_actions.join(", ")} onChange={(event) => patch({ available_actions: event.target.value.split(",").map((item) => item.trim()).filter(Boolean) })} /></label>

          {(scenario.rollouts > 20000 || scenario.cfr_iterations > 20000) && <div className="warning">Large runs may take noticeably longer in local Python.</div>}
          {error && <div className="error">{error}</div>}
          <button className="run-button" onClick={solve} disabled={loading}>
            <Play size={18} /> {loading ? "Solving..." : "Run Solver"}
          </button>
        </aside>

        <section className="workspace">
          <section className="metrics">
            <Metric icon={<Gauge size={18} />} label="Hero equity" value={result ? percent(result.equity.hero_equity) : "--"} />
            <Metric label="Win / Tie / Loss" value={result ? `${percent(result.equity.win_pct)} / ${percent(result.equity.tie_pct)} / ${percent(result.equity.loss_pct)}` : "--"} />
            <Metric label="Best pure action" value={result?.best_pure_action ?? "--"} />
            <Metric label="Inferred combos" value={result ? String(result.equity.villain_combos) : "--"} />
          </section>

          <div className="chart-grid">
            <ChartPanel title="Action Frequencies">
              <ResponsiveContainer width="100%" height={230}>
                <BarChart data={strategyData}><CartesianGrid stroke="#263447" /><XAxis dataKey="action" stroke="#9fb0c7" /><YAxis stroke="#9fb0c7" /><Tooltip /><Bar dataKey="frequency">{strategyData.map((_, index) => <Cell key={index} fill={palette[index % palette.length]} />)}</Bar></BarChart>
              </ResponsiveContainer>
            </ChartPanel>
            <ChartPanel title="EV By Action">
              <ResponsiveContainer width="100%" height={230}>
                <BarChart data={evData}><CartesianGrid stroke="#263447" /><XAxis dataKey="action" stroke="#9fb0c7" /><YAxis stroke="#9fb0c7" /><Tooltip /><Bar dataKey="ev" fill="#59d4c8" /></BarChart>
              </ResponsiveContainer>
            </ChartPanel>
            <ChartPanel title="CFR Convergence">
              <ResponsiveContainer width="100%" height={230}>
                <LineChart data={result?.convergence_history ?? []}><CartesianGrid stroke="#263447" /><XAxis dataKey="iteration" stroke="#9fb0c7" /><YAxis stroke="#9fb0c7" /><Tooltip /><Line type="monotone" dataKey="exploitability_proxy" stroke="#f7c948" dot={false} /><Line type="monotone" dataKey="strategy_stability" stroke="#8ea7ff" dot={false} /></LineChart>
              </ResponsiveContainer>
            </ChartPanel>
            <ChartPanel title="Cumulative Regret">
              <ResponsiveContainer width="100%" height={230}>
                <LineChart data={result?.convergence_history ?? []}><CartesianGrid stroke="#263447" /><XAxis dataKey="iteration" stroke="#9fb0c7" /><YAxis stroke="#9fb0c7" /><Tooltip /><Line type="monotone" dataKey="cumulative_regret" stroke="#e86aa7" dot={false} /></LineChart>
              </ResponsiveContainer>
            </ChartPanel>
            <ChartPanel title="Simulated Returns">
              <ResponsiveContainer width="100%" height={210}>
                <BarChart data={returnHistogram}><CartesianGrid stroke="#263447" /><XAxis dataKey="bucket" stroke="#9fb0c7" /><YAxis stroke="#9fb0c7" /><Tooltip /><Bar dataKey="count" fill="#7ee787" /></BarChart>
              </ResponsiveContainer>
            </ChartPanel>
            <Explanation result={result} />
          </div>

          <RangeMatrix result={result} />
        </section>
      </section>
    </main>
  );
}

function Metric({ label, value, icon }: { label: string; value: string; icon?: React.ReactNode }) {
  return <div className="metric"><span>{icon}{label}</span><strong>{value}</strong></div>;
}

function ChartPanel({ title, children }: { title: string; children: React.ReactNode }) {
  return <section className="panel"><h2>{title}</h2>{children}</section>;
}

function Explanation({ result }: { result: SolveResult | null }) {
  return (
    <section className="panel explanation">
      <h2>Solver Explanation</h2>
      {result ? (
        <>
          <div className="bucket-row"><span>Hand</span><strong>{result.abstraction_summary.hand_strength_bucket}</strong></div>
          <div className="bucket-row"><span>Board</span><strong>{result.abstraction_summary.board_texture_bucket}</strong></div>
          <div className="bucket-row"><span>SPR</span><strong>{result.abstraction_summary.spr.toFixed(2)} ({result.abstraction_summary.spr_bucket})</strong></div>
          <div className="bucket-row"><span>Villain range</span><strong>{result.abstraction_summary.villain_range_assumption.source} / {result.abstraction_summary.villain_range_assumption.confidence}</strong></div>
          <p>{result.abstraction_summary.villain_range_assumption.rationale}</p>
          <p className="range-text">{result.abstraction_summary.villain_range_assumption.range}</p>
          <p>{result.mixed_strategy_explanation}</p>
          <p>{result.abstraction_summary.note}</p>
        </>
      ) : <p>Run the solver to inspect the abstraction and mixed strategy rationale.</p>}
    </section>
  );
}

function RangeMatrix({ result }: { result: SolveResult | null }) {
  const matrix = result?.abstraction_summary.villain_range_matrix ?? {};
  return (
    <section className="panel range-panel">
      <h2>Inferred Villain Range Matrix</h2>
      <div className="matrix">
        {ranks.flatMap((row, rowIndex) =>
          ranks.map((col, colIndex) => {
            const label = rowIndex === colIndex ? `${row}${col}` : rowIndex < colIndex ? `${row}${col}s` : `${col}${row}o`;
            const count = matrix[label] ?? 0;
            return <div key={label} className={count ? "cell active" : "cell"} title={`${label}: ${count} combos`}>{label}</div>;
          })
        )}
      </div>
    </section>
  );
}

createRoot(document.getElementById("root")!).render(<App />);
