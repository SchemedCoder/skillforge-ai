import React, { useEffect, useState } from 'react';
import { Award, CheckCircle2, HelpCircle, Send, Trophy } from 'lucide-react';
import { api } from '../api';

export default function ArcadeView() {
  const [quests, setQuests] = useState([]);
  const [selectedId, setSelectedId] = useState('');
  const [leaderboard, setLeaderboard] = useState([]);
  const [learnerName, setLearnerName] = useState('Aarav Mehta');
  const [learnerRole, setLearnerRole] = useState('Software Engineer');
  const [submission, setSubmission] = useState('');
  const [showHint, setShowHint] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const loadData = () => {
    Promise.all([api.listQuests(), api.leaderboard()])
      .then(([qs, lb]) => {
        setQuests(qs);
        setLeaderboard(lb);
        if (qs.length > 0 && !selectedId) {
          setSelectedId(qs[0].quest_id);
          setLearnerRole(qs[0].role);
        }
      })
      .catch((err) => setError(err.message));
  };

  useEffect(() => {
    loadData();
  }, []);

  const activeQuest = quests.find((q) => q.quest_id === selectedId);

  const handleSelectQuest = (q) => {
    setSelectedId(q.quest_id);
    setLearnerRole(q.role);
    setSubmission('');
    setResult(null);
    setShowHint(false);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!activeQuest) return;
    setSubmitting(true);
    setError('');
    try {
      const graded = await api.submitQuest({
        quest_id: activeQuest.quest_id,
        learner_name: learnerName,
        learner_role: learnerRole,
        submission,
      });
      setResult(graded);
      const lb = await api.leaderboard();
      setLeaderboard(lb);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="stack-lg">
      <div className="page-header">
        <div>
          <h1 className="page-title">Gamified Hands-On Skill Lab</h1>
          <p className="page-subtitle">
            Replace passive slideware with timed enterprise missions. Learners submit real prompts,
            pipeline specs, or CFO pitches and receive instant rubric scoring, XP, and role badges.
          </p>
        </div>
        <span className="tag tag-gold">
          <Trophy size={13} /> Pass Threshold: 65/100
        </span>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      <div className="grid-2">
        <div className="stack-md">
          <div className="surface stack-sm">
            <h2 className="card-title">Select a Role Mission</h2>
            {quests.map((q) => (
              <button
                key={q.quest_id}
                type="button"
                className="surface-subtle"
                style={{
                  textAlign: 'left',
                  cursor: 'pointer',
                  borderColor:
                    q.quest_id === selectedId ? 'var(--accent-primary)' : 'var(--border-light)',
                  background:
                    q.quest_id === selectedId ? 'var(--accent-primary-soft)' : 'var(--bg-subtle)',
                }}
                onClick={() => handleSelectQuest(q)}
              >
                <div className="row-between">
                  <strong style={{ fontSize: '13.5px' }}>{q.title}</strong>
                  <span className="tag tag-gold mono">+{q.xp_reward} XP</span>
                </div>
                <div className="row-wrap" style={{ marginTop: '6px' }}>
                  <span className="tag tag-navy">{q.role}</span>
                  <span className="tag">{q.difficulty}</span>
                  <span className="muted" style={{ fontSize: '12px' }}>
                    Badge: {q.badge_name}
                  </span>
                </div>
              </button>
            ))}
          </div>

          <div className="surface">
            <h2 className="card-title">Cohort Leaderboard</h2>
            <p className="card-desc">Top learners ranked by verified XP and rubric mastery.</p>
            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th style={{ width: '48px' }}>#</th>
                    <th>Learner</th>
                    <th>XP</th>
                    <th>Badges</th>
                  </tr>
                </thead>
                <tbody>
                  {leaderboard.map((row) => (
                    <tr key={`${row.learner_name}-${row.rank}`}>
                      <td className="mono" style={{ fontWeight: 700 }}>{row.rank}</td>
                      <td>
                        <div style={{ fontWeight: 600 }}>{row.learner_name}</div>
                        <div className="muted" style={{ fontSize: '12px' }}>
                          {row.learner_role} · best {row.best_score}/100
                        </div>
                      </td>
                      <td className="mono" style={{ fontWeight: 700, color: 'var(--accent-primary)' }}>
                        {row.total_xp}
                      </td>
                      <td>
                        <div className="row-wrap" style={{ gap: '4px' }}>
                          {row.badges.length > 0 ? (
                            row.badges.map((b) => (
                              <span key={b} className="tag tag-gold" style={{ fontSize: '10.5px' }}>
                                <Award size={11} /> {b}
                              </span>
                            ))
                          ) : (
                            <span className="muted" style={{ fontSize: '12px' }}>—</span>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <div className="stack-md">
          {activeQuest && (
            <form className="surface stack-md" onSubmit={handleSubmit}>
              <div className="row-between">
                <span className="tag tag-navy">{activeQuest.role}</span>
                <button
                  type="button"
                  className="btn btn-ghost btn-sm"
                  onClick={() => setShowHint((v) => !v)}
                >
                  <HelpCircle size={14} /> {showHint ? 'Hide Hint' : 'Show Hint'}
                </button>
              </div>
              <div>
                <h2 className="card-title" style={{ fontSize: '20px' }}>{activeQuest.title}</h2>
                <p style={{ marginTop: '8px', color: 'var(--ink-primary)' }}>
                  {activeQuest.scenario}
                </p>
                <p className="secondary" style={{ marginTop: '8px', fontSize: '13px' }}>
                  <strong>Objective:</strong> {activeQuest.objective}
                </p>
              </div>

              {showHint && (
                <div className="alert alert-info">
                  <strong>Facilitator Hint:</strong> {activeQuest.sample_hint}
                </div>
              )}

              <div>
                <div className="kpi-label" style={{ marginBottom: '6px' }}>Grading Rubric</div>
                <div className="row-wrap">
                  {activeQuest.rubric.map((r) => (
                    <span key={r.criterion} className="tag">
                      {r.criterion} ({r.weight}%)
                    </span>
                  ))}
                </div>
              </div>

              <div className="grid-2" style={{ gap: '12px' }}>
                <div className="field">
                  <label>Learner Name</label>
                  <input
                    className="input"
                    value={learnerName}
                    onChange={(e) => setLearnerName(e.target.value)}
                    required
                  />
                </div>
                <div className="field">
                  <label>Role Track</label>
                  <input
                    className="input"
                    value={learnerRole}
                    onChange={(e) => setLearnerRole(e.target.value)}
                    required
                  />
                </div>
              </div>

              <div className="field">
                <label>Your Solution (Prompt, Pipeline Spec, or Executive Response)</label>
                <textarea
                  id="quest-submission-input"
                  className="textarea"
                  style={{ minHeight: '150px' }}
                  placeholder="Write your response covering every rubric criterion above (min 20 chars)…"
                  value={submission}
                  onChange={(e) => setSubmission(e.target.value)}
                  required
                />
              </div>

              <button
                id="btn-submit-quest"
                type="submit"
                className="btn btn-primary"
                disabled={submitting}
              >
                <Send size={15} />
                {submitting ? 'Evaluating Rubric…' : 'Submit & Grade Mission'}
              </button>
            </form>
          )}

          {result && (
            <section className="surface stack-md">
              <div className="row-between">
                <div>
                  <span className={`tag ${result.passed ? 'tag-teal' : 'tag-warm'}`}>
                    {result.passed ? 'Mission Passed' : 'Revision Recommended'}
                  </span>
                  <h3 className="card-title" style={{ marginTop: '6px', fontSize: '20px' }}>
                    Score: {result.total_score} / 100 · +{result.xp_awarded} XP
                  </h3>
                </div>
                {result.badge_earned && (
                  <span className="tag tag-gold" style={{ fontSize: '12.5px', padding: '6px 12px' }}>
                    <Award size={14} /> Unlocked: {result.badge_earned}
                  </span>
                )}
              </div>
              <p style={{ fontSize: '14px' }}>{result.feedback?.coach_summary}</p>
              <div className="stack-sm">
                {(result.feedback?.criteria || []).map((c) => (
                  <div key={c.criterion}>
                    <div className="row-between" style={{ fontSize: '13px', marginBottom: '4px' }}>
                      <span className="row-wrap" style={{ gap: '6px' }}>
                        <CheckCircle2
                          size={14}
                          color={c.passed ? '#0f5c4d' : '#b4532a'}
                        />
                        <strong>{c.criterion}</strong>
                      </span>
                      <span className="mono">{c.score} / {c.weight}</span>
                    </div>
                    <div className="bar-track">
                      <div
                        className={`bar-fill ${c.passed ? '' : 'warm'}`}
                        style={{ width: `${Math.min(100, (c.score / c.weight) * 100)}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
              {result.feedback?.improvements?.length > 0 && (
                <div className="surface-subtle">
                  <div className="kpi-label" style={{ marginBottom: '6px' }}>Next-Level Feedback</div>
                  <ul style={{ paddingLeft: '18px', fontSize: '13px', color: 'var(--ink-secondary)' }}>
                    {result.feedback.improvements.map((gap, i) => (
                      <li key={i} style={{ marginBottom: '3px' }}>
                        {gap.replaceAll('**', '')}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </section>
          )}
        </div>
      </div>
    </div>
  );
}
