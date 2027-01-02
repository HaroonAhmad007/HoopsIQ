import React, { useEffect, useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, CartesianGrid, Legend
} from "recharts";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
const COLORS = ["#38bdf8", "#818cf8", "#f472b6", "#34d399", "#fbbf24"];

const EDA_CHARTS = [
  { file: "01_home_win_by_season.png", title: "Home Win Rate by Season" },
  { file: "02_total_points_distribution.png", title: "Total Points Distribution" },
  { file: "03_home_vs_away_score_boxplot.png", title: "Home vs Away Score Comparison" },
  { file: "04_rest_days_vs_win.png", title: "Rest Days vs Home Win Rate" },
  { file: "05_rolling_form_vs_win.png", title: "Rolling 10-Game Form vs Outcome" },
  { file: "06_h2h_win_rates.png", title: "Head-to-Head Home Win Rate" },
  { file: "07_correlation_heatmap.png", title: "Feature Correlation Heatmap" },
  { file: "08_team_win_pct.png", title: "Top 15 Teams by Win Rate" },
  { file: "09_three_point_trend.png", title: "3-Point Attempts Trend" },
  { file: "10_bubble_home_win_dip.png", title: "Bubble/COVID Home Win Dip" }
];

export default function App() {
  const [tab, setTab] = useState("overview");
  const [summary, setSummary] = useState(null);
  const [games, setGames] = useState([]);
  const [teams, setTeams] = useState([]);
  const [players, setPlayers] = useState([]);
  const [season, setSeason] = useState("All");
  const [teamFilter, setTeamFilter] = useState("All");
  const [search, setSearch] = useState("");
  const [homeTeam, setHomeTeam] = useState(1610612738);
  const [awayTeam, setAwayTeam] = useState(1610612748);
  const [neutral, setNeutral] = useState(0);
  const [homeRest, setHomeRest] = useState(2);
  const [awayRest, setAwayRest] = useState(2);
  const [pred, setPred] = useState(null);
  const [question, setQuestion] = useState("");
  const [chat, setChat] = useState(null);
  const [loadingAsk, setLoadingAsk] = useState(false);

  useEffect(() => {
    fetch(`${API}/summary`).then(r => r.json()).then(setSummary).catch(() => {});
    fetch(`${API}/teams`).then(r => r.json()).then(setTeams).catch(() => {});
    fetch(`${API}/players?limit=60`).then(r => r.json()).then(setPlayers).catch(() => {});
  }, []);

  useEffect(() => {
    const params = new URLSearchParams();
    if (season !== "All") params.set("season", season);
    if (teamFilter !== "All") params.set("team", teamFilter);
    params.set("limit", "100");
    fetch(`${API}/games?${params.toString()}`).then(r => r.json()).then(setGames).catch(() => {});
  }, [season, teamFilter]);

  const runPredict = async () => {
    const res = await fetch(`${API}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        hometeamId: Number(homeTeam),
        awayteamId: Number(awayTeam),
        neutral_site: Number(neutral),
        nba_cup: 0,
        home_rest_days: Number(homeRest),
        away_rest_days: Number(awayRest)
      })
    });
    setPred(await res.json());
  };

  const askAI = async () => {
    if (!question.trim()) return;
    setLoadingAsk(true);
    try {
      const res = await fetch(`${API}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question })
      });
      setChat(await res.json());
    } finally {
      setLoadingAsk(false);
    }
  };

  const filteredGames = games.filter(g =>
    `${g.hometeamName} ${g.awayteamName} ${g.season}`.toLowerCase().includes(search.toLowerCase())
  );

  const probData = pred ? [
    { name: "Home Win", value: pred.home_win_probability },
    { name: "Away Win", value: pred.away_win_probability }
  ] : [];

  return (
    <div>
      <header>
        <h1>HoopsIQ</h1>
        <span style={{ color: "#94a3b8", fontSize: 13 }}>NBA Game Outcome Predictor (2015-16 to Present)</span>
      </header>
      <nav>
        {[
          ["overview", "Overview"],
          ["explore", "Explore Data"],
          ["eda", "EDA & Insights"],
          ["predict", "Predictions"],
          ["ask", "AI Assistant"],
          ["about", "About & Methodology"]
        ].map(([key, label]) => (
          <button key={key} className={tab === key ? "active" : ""} onClick={() => setTab(key)}>
            {label}
          </button>
        ))}
      </nav>
      <main>
        {tab === "overview" && summary && (
          <>
            <div className="grid">
              <div className="card"><h3>Total Games</h3><div className="val">{summary.total_games.toLocaleString()}</div></div>
              <div className="card"><h3>Home Win Rate</h3><div className="val">{(summary.home_win_rate * 100).toFixed(1)}%</div></div>
              <div className="card"><h3>Avg Home Score</h3><div className="val">{summary.avg_home_score}</div></div>
              <div className="card"><h3>Avg Away Score</h3><div className="val">{summary.avg_away_score}</div></div>
              <div className="card"><h3>Model Accuracy</h3><div className="val">{(summary.model_accuracy * 100).toFixed(1)}%</div></div>
              <div className="card"><h3>Baseline Accuracy</h3><div className="val">{(summary.baseline_accuracy * 100).toFixed(1)}%</div></div>
            </div>
            <div className="section">
              <h2>Model Evaluation Summary</h2>
              <table>
                <thead><tr><th>Model</th><th>Accuracy</th><th>Precision</th><th>Recall</th><th>F1</th><th>ROC-AUC</th></tr></thead>
                <tbody>
                  {["baseline_home", "logistic_regression", "random_forest"].map(k => (
                    <tr key={k}>
                      <td>{k}</td>
                      <td>{summary.metrics[k].accuracy}</td>
                      <td>{summary.metrics[k].precision}</td>
                      <td>{summary.metrics[k].recall}</td>
                      <td>{summary.metrics[k].f1}</td>
                      <td>{summary.metrics[k].roc_auc}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="section">
              <h2>Top Predictive Features (Random Forest)</h2>
              <div style={{ width: "100%", height: 260 }}>
                <ResponsiveContainer>
                  <BarChart data={summary.feature_importance}>
                    <CartesianGrid stroke="#334155" strokeDasharray="3 3" />
                    <XAxis dataKey="feature" tick={{ fill: "#94a3b8", fontSize: 11 }} />
                    <YAxis tick={{ fill: "#94a3b8" }} />
                    <Tooltip />
                    <Bar dataKey="importance" fill="#38bdf8" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </>
        )}

        {tab === "explore" && (
          <div className="section">
            <h2>Game Explorer</h2>
            <div className="row" style={{ marginBottom: 12 }}>
              <input placeholder="Search team or season..." value={search} onChange={e => setSearch(e.target.value)} />
              <select value={season} onChange={e => setSeason(e.target.value)}>
                <option value="All">All Seasons</option>
                {(summary?.seasons || []).map(s => <option key={s} value={s}>{s}</option>)}
              </select>
              <select value={teamFilter} onChange={e => setTeamFilter(e.target.value)}>
                <option value="All">All Teams</option>
                {teams.map(t => <option key={t.teamId} value={t.team}>{t.team}</option>)}
              </select>
            </div>
            <table>
              <thead><tr><th>Date</th><th>Season</th><th>Home</th><th>Away</th><th>Score</th><th>Home Win</th></tr></thead>
              <tbody>
                {filteredGames.slice(0, 60).map(g => (
                  <tr key={g.gameId}>
                    <td>{String(g.gameDate).slice(0, 10)}</td>
                    <td>{g.season}</td>
                    <td>{g.hometeamName}</td>
                    <td>{g.awayteamName}</td>
                    <td>{g.homeScore} - {g.awayScore}</td>
                    <td>{g.homeWin ? "Yes" : "No"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {tab === "eda" && (
          <>
            <div className="section">
              <h2>Interactive Team Home-Win Rate (Recharts)</h2>
              <div style={{ width: "100%", height: 300 }}>
                <ResponsiveContainer>
                  <BarChart data={teams.slice(0, 15)}>
                    <CartesianGrid stroke="#334155" strokeDasharray="3 3" />
                    <XAxis dataKey="team" tick={{ fill: "#94a3b8", fontSize: 11 }} />
                    <YAxis tick={{ fill: "#94a3b8" }} />
                    <Tooltip />
                    <Bar dataKey="home_win_rate" fill="#818cf8" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
            <div className="section">
              <h2>Python EDA Visualizations (Matplotlib & Seaborn)</h2>
              <div className="grid">
                {EDA_CHARTS.map(c => (
                  <div key={c.file} className="card">
                    <h3>{c.title}</h3>
                    <img className="chart-img" src={`/charts/${c.file}`} alt={c.title} />
                  </div>
                ))}
              </div>
            </div>
          </>
        )}

        {tab === "predict" && (
          <>
            <div className="section">
              <h2>Pre-Game Win Probability</h2>
              <div className="row">
                <div>
                  <div style={{ fontSize: 12, color: "#94a3b8" }}>Home Team</div>
                  <select value={homeTeam} onChange={e => setHomeTeam(Number(e.target.value))}>
                    {teams.map(t => <option key={t.teamId} value={t.teamId}>{t.team}</option>)}
                  </select>
                </div>
                <div>
                  <div style={{ fontSize: 12, color: "#94a3b8" }}>Away Team</div>
                  <select value={awayTeam} onChange={e => setAwayTeam(Number(e.target.value))}>
                    {teams.map(t => <option key={t.teamId} value={t.teamId}>{t.team}</option>)}
                  </select>
                </div>
                <div>
                  <div style={{ fontSize: 12, color: "#94a3b8" }}>Home Rest Days</div>
                  <input type="number" min="0" max="14" value={homeRest} onChange={e => setHomeRest(e.target.value)} style={{ width: 90 }} />
                </div>
                <div>
                  <div style={{ fontSize: 12, color: "#94a3b8" }}>Away Rest Days</div>
                  <input type="number" min="0" max="14" value={awayRest} onChange={e => setAwayRest(e.target.value)} style={{ width: 90 }} />
                </div>
                <div>
                  <div style={{ fontSize: 12, color: "#94a3b8" }}>Neutral Site</div>
                  <select value={neutral} onChange={e => setNeutral(e.target.value)}>
                    <option value={0}>No</option>
                    <option value={1}>Yes</option>
                  </select>
                </div>
                <button className="primary" onClick={runPredict}>Predict</button>
              </div>
            </div>
            {pred && (
              <div className="section">
                <h2>{pred.prediction} ({(pred.home_win_probability * 100).toFixed(1)}% Home Probability)</h2>
                <div style={{ width: "100%", height: 240 }}>
                  <ResponsiveContainer>
                    <PieChart>
                      <Pie data={probData} dataKey="value" nameKey="name" outerRadius={85} label>
                        {probData.map((_, i) => <Cell key={i} fill={COLORS[i]} />)}
                      </Pie>
                      <Tooltip />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
                <h3>Top Factors</h3>
                <ul>
                  {pred.top_factors.map(f => <li key={f.feature}>{f.feature}: {f.importance}</li>)}
                </ul>
                <p style={{ color: "#94a3b8", fontSize: 13 }}>Model estimate from historical data only, not a guarantee or betting advice.</p>
              </div>
            )}
          </>
        )}

        {tab === "ask" && (
          <div className="section">
            <h2>NBA Domain AI Assistant (RAG + FAISS)</h2>
            <div className="row">
              <input style={{ minWidth: 360 }} value={question} onChange={e => setQuestion(e.target.value)} placeholder="Ask: Why do NBA home teams have an advantage?" />
              <button className="primary" onClick={askAI} disabled={loadingAsk}>{loadingAsk ? "Searching..." : "Ask"}</button>
            </div>
            {chat && (
              <div style={{ marginTop: 16 }}>
                <div className="source-box" style={{ whiteSpace: "pre-wrap" }}>{chat.answer}</div>
                <h4>Sources</h4>
                {chat.sources.map((s, i) => (
                  <div key={i} className="source-box">
                    <strong>[{i + 1}] {s.source}</strong>
                    <div>{s.snippet}</div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {tab === "about" && (
          <div className="section">
            <h2>About & Methodology</h2>
            <p><strong>Dataset:</strong> Kaggle NBA Dataset: Box Scores and Stats (eoinamoore), Version 590, CC0. Regular-season games from 2015-16 onward (13,601 games).</p>
            <p><strong>Target:</strong> Binary homeWin (1 = Home Win, 0 = Away Win).</p>
            <p><strong>Leakage control:</strong> Chronological split (train 2015-16 to 2024-25, test 2025-26); all rolling features use shift(1) before rolling(10).</p>
            <p><strong>RAG:</strong> LangChain + sentence-transformers + FAISS over 6 NBA domain documents; numeric queries should use analytics endpoints.</p>
            <p><strong>Limitations:</strong> No injury, lineup, or betting-odds features; Render free tier may sleep after inactivity.</p>
          </div>
        )}
      </main>
    </div>
  );
}
