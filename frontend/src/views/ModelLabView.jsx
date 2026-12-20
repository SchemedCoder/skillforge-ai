import React, { useEffect, useState } from 'react';
import { ShieldCheck, Sliders, Activity, Play } from 'lucide-react';
import { api } from '../api';

const DEFAULT_TRAIN = {
  learning_rate: 0.35,
  epochs: 240,
  l2_reg: 0.01,
  decision_threshold: 0.45,
  include_engineered: true,
  fn_loss_usd: 12000,
  fp_loss_usd: 1800,
};

const DEFAULT_APPLICANT = {
  segment: 'MSME Working Capital',
  credit_score: 605,
  debt_to_income: 0.54,
  utilization_ratio: 0.84,
  missed_payments_12m: 2,
  annual_income_usd: 68000,
  loan_amount_usd: 64000,
  tenure_months: 16,
};

export default function ModelLabView() {
  const [trainForm, setTrainForm] = useState(DEFAULT_TRAIN);
  const [model, setModel] = useState(null);
  const [training, setTraining] = useState(false);
  const [applicant, setApplicant] = useState(DEFAULT_APPLICANT);
  const [scoreResult, setScoreResult] = useState(null);
  const [scoring, setScoring] = useState(false);
  const [history, setHistory] = useState([]);
  const [error, setError] = useState('');

  const loadLatest = () => {
    Promise.all([api.modelLatest(), api.modelHistory()])
      .then(([m, hist]) => {
        setModel(m);
        setHistory(hist);
      })
      .catch((err) => setError(err.message));
  };

  useEffect(() => {
    loadLatest();
    api.modelScore(DEFAULT_APPLICANT).then(setScoreResult).catch(() => {});
  }, []);

  const handleTrain = async (e) => {
    e.preventDefault();
    setTraining(true);
    setError('');
    try {
      const m = await api.modelTrain({
        learning_rate: Number(trainForm.learning_rate),
        epochs: Number(trainForm.epochs),
        l2_reg: Number(trainForm.l2_reg),
        decision_threshold: Number(trainForm.decision_threshold),
        include_engineered: Boolean(trainForm.include_engineered),
        fn_loss_usd: Number(trainForm.fn_loss_usd),
        fp_loss_usd: Number(trainForm.fp_loss_usd),
      });
      setModel(m);
      const [hist, rescored] = await Promise.all([
        api.modelHistory(),
        api.modelScore(applicant),
      ]);
      setHistory(hist);
      setScoreResult(rescored);
    } catch (err) {
      setError(err.message);
    } finally {
      setTraining(false);
    }
  };

  const handleScore = async (e) => {
    e.preventDefault();
    setScoring(true);
    setError('');
    try {
      const res = await api.modelScore({
        ...applicant,
        credit_score: Number(applicant.credit_score),
        debt_to_income: Number(applicant.debt_to_income),
        utilization_ratio: Number(applicant.utilization_ratio),
        missed_payments_12m: Number(applicant.missed_payments_12m),
        annual_income_usd: Number(applicant.annual_income_usd),
        loan_amount_usd: Number(applicant.loan_amount_usd),
        tenure_months: Number(applicant.tenure_months),
      });
      setScoreResult(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setScoring(false);
    }
  };

  const cm = model?.metrics?.confusion_matrix;

  return (
    <div className="stack-lg">
      <div className="page-header">
        <div>
          <h1 className="page-title">BFSI Model Building &amp; Explainability Lab</h1>
          <p className="page-subtitle">
            Demonstrates the gold-standard BFSI enterprise pattern: deterministic ML scoring from a
            Bronze→Silver→Gold feature store (<code>gold_bfsi_features</code>) paired with a
            zero-hallucination GenAI underwriting &amp; adverse-action explanation agent.
          </p>
        </div>
        {model && (
          <span className="tag tag-teal mono">
            {model.model_id} · AUC {model.metrics.roc_auc}
          </span>
        )}
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {model && (
        <div className="grid-4">
          <div className="kpi-card">
            <div className="kpi-label">Held-Out ROC-AUC</div>
            <div className="kpi-value">{model.metrics.roc_auc}</div>
            <div className="kpi-hint">Brier score {model.metrics.brier_score} (test n={model.dataset.test_rows})</div>
          </div>
          <div className="kpi-card">
            <div className="kpi-label">Precision / Recall</div>
            <div className="kpi-value" style={{ fontSize: '24px', marginTop: '8px' }}>
              {(model.metrics.precision * 100).toFixed(1)}% / {(model.metrics.recall * 100).toFixed(1)}%
            </div>
            <div className="kpi-hint">F1 score {model.metrics.f1} @ thr {model.metrics.threshold}</div>
          </div>
          <div className="kpi-card">
            <div className="kpi-label">Net Loss Avoided</div>
            <div className="kpi-value">
              ${Math.round(model.metrics.savings_vs_no_model_usd / 1000)}k
            </div>
            <div className="kpi-hint">vs. approve-all baseline (test cohort)</div>
          </div>
          <div className="kpi-card">
            <div className="kpi-label">Gold Feature Store</div>
            <div className="kpi-value">{model.dataset.total_rows}</div>
            <div className="kpi-hint">{model.dataset.default_rate_pct}% 12m default rate</div>
          </div>
        </div>
      )}

      <div className="split-layout">
        <form className="surface stack-md" onSubmit={handleTrain}>
          <div className="row-between">
            <h2 className="card-title">
              <Sliders size={15} style={{ verticalAlign: 'middle', marginRight: '6px' }} />
              Train &amp; Tune PD Model
            </h2>
          </div>
          <p className="card-desc" style={{ marginBottom: 0 }}>
            L2 Logistic Regression trained on standardized train-only splits (zero leakage).
          </p>

          <label style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '13px', fontWeight: 600, cursor: 'pointer' }}>
            <input
              type="checkbox"
              checked={trainForm.include_engineered}
              onChange={(e) => setTrainForm({ ...trainForm, include_engineered: e.target.checked })}
            />
            Include engineered Gold ratios (LTI &amp; thin tenure)
          </label>

          <div className="range-row">
            <div className="row-between" style={{ fontSize: '12.5px' }}>
              <span style={{ fontWeight: 600 }}>Decision Threshold</span>
              <span className="mono">{trainForm.decision_threshold}</span>
            </div>
            <input
              type="range"
              min="0.2"
              max="0.75"
              step="0.05"
              value={trainForm.decision_threshold}
              onChange={(e) => setTrainForm({ ...trainForm, decision_threshold: Number(e.target.value) })}
            />
          </div>

          <div className="grid-2" style={{ gap: '12px' }}>
            <div className="field">
              <label>Learning Rate</label>
              <input
                type="number"
                step="0.05"
                min="0.05"
                max="2"
                className="input"
                value={trainForm.learning_rate}
                onChange={(e) => setTrainForm({ ...trainForm, learning_rate: e.target.value })}
              />
            </div>
            <div className="field">
              <label>Epochs</label>
              <input
                type="number"
                step="20"
                min="40"
                max="800"
                className="input"
                value={trainForm.epochs}
                onChange={(e) => setTrainForm({ ...trainForm, epochs: e.target.value })}
              />
            </div>
          </div>

          <div className="grid-2" style={{ gap: '12px' }}>
            <div className="field">
              <label>FN Loss ($)</label>
              <input
                type="number"
                step="500"
                className="input"
                value={trainForm.fn_loss_usd}
                onChange={(e) => setTrainForm({ ...trainForm, fn_loss_usd: e.target.value })}
              />
            </div>
            <div className="field">
              <label>FP Cost ($)</label>
              <input
                type="number"
                step="200"
                className="input"
                value={trainForm.fp_loss_usd}
                onChange={(e) => setTrainForm({ ...trainForm, fp_loss_usd: e.target.value })}
              />
            </div>
          </div>

          <button id="btn-train-model" type="submit" className="btn btn-primary" disabled={training}>
            <Play size={15} /> {training ? 'Training on Gold Store…' : 'Retrain & Evaluate Model'}
          </button>

          {history.length > 0 && (
            <>
              <hr className="divider" style={{ margin: '6px 0' }} />
              <div className="kpi-label">Recent Experiment Runs</div>
              <div className="stack-sm">
                {history.slice(0, 4).map((run) => (
                  <div key={run.model_id} className="row-between surface-subtle" style={{ padding: '8px 11px', fontSize: '12px' }}>
                    <span className="mono">{run.model_id}</span>
                    <span className="mono muted">
                      AUC {run.roc_auc} · F1 {run.f1} · {run.include_engineered ? '6f' : '4f'}
                    </span>
                  </div>
                ))}
              </div>
            </>
          )}
        </form>

        <div className="stack-md">
          {model && (
            <>
              <div className="grid-2" style={{ alignItems: 'start' }}>
                <section className="surface">
                  <h3 className="card-title">Feature Importance (Standardized Weights)</h3>
                  <p className="card-desc">Relative log-odds weight learned from the Gold feature store.</p>
                  <div className="stack-sm">
                    {model.feature_importance.map((f) => (
                      <div key={f.key}>
                        <div className="row-between" style={{ fontSize: '12.5px', marginBottom: '4px', flexWrap: 'nowrap' }}>
                          <span style={{ fontWeight: 600 }}>{f.label}</span>
                          <span className="mono muted" style={{ fontSize: '11.5px', whiteSpace: 'nowrap' }}>
                            {f.weight >= 0 ? `+${f.weight}` : f.weight}
                          </span>
                        </div>
                        <div className="bar-track">
                          <div
                            className={`bar-fill ${f.kind === 'engineered' ? 'navy' : ''}`}
                            style={{ width: `${f.abs_importance_pct}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </section>

                <section className="surface stack-md">
                  <div>
                    <h3 className="card-title">Confusion Matrix (Test Set)</h3>
                    <p className="card-desc" style={{ marginBottom: 0 }}>
                      Threshold = {model.metrics.threshold} · Accuracy {(model.metrics.accuracy * 100).toFixed(1)}%
                    </p>
                  </div>
                  {cm && (
                    <div className="grid-2" style={{ gap: '10px' }}>
                      <div className="surface-subtle">
                        <div className="kpi-label">TP · Caught</div>
                        <div style={{ fontSize: '22px', fontWeight: 700, color: 'var(--accent-primary)' }}>{cm.tp}</div>
                      </div>
                      <div className="surface-subtle">
                        <div className="kpi-label">FN · Missed</div>
                        <div style={{ fontSize: '22px', fontWeight: 700, color: 'var(--accent-warm)' }}>{cm.fn}</div>
                      </div>
                      <div className="surface-subtle">
                        <div className="kpi-label">FP · Review</div>
                        <div style={{ fontSize: '22px', fontWeight: 700, color: 'var(--accent-navy)' }}>{cm.fp}</div>
                      </div>
                      <div className="surface-subtle">
                        <div className="kpi-label">TN · Approved</div>
                        <div style={{ fontSize: '22px', fontWeight: 700 }}>{cm.tn}</div>
                      </div>
                    </div>
                  )}
                </section>
              </div>

              <section className="surface">
                <h3 className="card-title">Threshold vs. Business Dollar Impact</h3>
                <p className="card-desc">
                  Helps BFSI risk &amp; business heads pick the cut-off minimizing expected credit loss plus false-decline cost.
                </p>
                <div className="table-wrap">
                  <table className="data-table" style={{ fontSize: '12.5px' }}>
                    <thead>
                      <tr>
                        <th style={{ padding: '9px 8px' }}>Thr</th>
                        <th style={{ padding: '9px 8px' }}>Prec</th>
                        <th style={{ padding: '9px 8px' }}>Recall</th>
                        <th style={{ padding: '9px 8px' }}>F1</th>
                        <th style={{ padding: '9px 8px' }}>Exp. Loss</th>
                        <th style={{ padding: '9px 8px' }}>Savings</th>
                      </tr>
                    </thead>
                    <tbody>
                      {model.threshold_sweep.map((row) => (
                        <tr key={row.threshold}>
                          <td className="mono" style={{ fontWeight: 700, padding: '10px 8px' }}>{row.threshold}</td>
                          <td className="mono" style={{ padding: '10px 8px' }}>{(row.precision * 100).toFixed(1)}%</td>
                          <td className="mono" style={{ padding: '10px 8px' }}>{(row.recall * 100).toFixed(1)}%</td>
                          <td className="mono" style={{ padding: '10px 8px' }}>{row.f1}</td>
                          <td className="mono" style={{ padding: '10px 8px' }}>${row.total_expected_cost_usd.toLocaleString()}</td>
                          <td style={{ padding: '10px 8px' }}>
                            <span className="tag tag-teal mono">
                              ${row.savings_vs_no_model_usd.toLocaleString()}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>
            </>
          )}

          <section className="surface stack-md">
            <div>
              <h3 className="card-title">
                <Activity size={15} style={{ verticalAlign: 'middle', marginRight: '6px' }} />
                Live Hybrid Sandbox: ML Score + GenAI Underwriting Memo
              </h3>
              <p className="card-desc" style={{ marginBottom: 0 }}>
                Adjust an applicant profile to see the deterministic PD probability and grounded adverse-action explanation.
              </p>
            </div>
            <form onSubmit={handleScore} className="stack-md">
              <div className="grid-4" style={{ gap: '10px' }}>
                <div className="field">
                  <label>Credit Score</label>
                  <input
                    type="number"
                    className="input"
                    min="300"
                    max="850"
                    value={applicant.credit_score}
                    onChange={(e) => setApplicant({ ...applicant, credit_score: Number(e.target.value) })}
                  />
                </div>
                <div className="field">
                  <label>DTI (0–1)</label>
                  <input
                    type="number"
                    step="0.02"
                    min="0"
                    max="1"
                    className="input"
                    value={applicant.debt_to_income}
                    onChange={(e) => setApplicant({ ...applicant, debt_to_income: Number(e.target.value) })}
                  />
                </div>
                <div className="field">
                  <label>Utilization (0–1)</label>
                  <input
                    type="number"
                    step="0.02"
                    min="0"
                    max="1"
                    className="input"
                    value={applicant.utilization_ratio}
                    onChange={(e) => setApplicant({ ...applicant, utilization_ratio: Number(e.target.value) })}
                  />
                </div>
                <div className="field">
                  <label>Missed Pmts (12m)</label>
                  <input
                    type="number"
                    min="0"
                    max="10"
                    className="input"
                    value={applicant.missed_payments_12m}
                    onChange={(e) => setApplicant({ ...applicant, missed_payments_12m: Number(e.target.value) })}
                  />
                </div>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1.55fr 1fr 1fr auto', gap: '10px', alignItems: 'end' }}>
                <div className="field">
                  <label>Segment</label>
                  <select
                    className="select"
                    value={applicant.segment}
                    onChange={(e) => setApplicant({ ...applicant, segment: e.target.value })}
                  >
                    <option>Retail Salaried</option>
                    <option>MSME Working Capital</option>
                    <option>Auto &amp; Mobility</option>
                    <option>Credit Card Line</option>
                  </select>
                </div>
                <div className="field">
                  <label>Income ($)</label>
                  <input
                    type="number"
                    className="input"
                    value={applicant.annual_income_usd}
                    onChange={(e) => setApplicant({ ...applicant, annual_income_usd: Number(e.target.value) })}
                  />
                </div>
                <div className="field">
                  <label>Loan ($)</label>
                  <input
                    type="number"
                    className="input"
                    value={applicant.loan_amount_usd}
                    onChange={(e) => setApplicant({ ...applicant, loan_amount_usd: Number(e.target.value) })}
                  />
                </div>
                <button id="btn-score-applicant" type="submit" className="btn btn-primary" disabled={scoring}>
                  {scoring ? 'Scoring…' : 'Score & Explain'}
                </button>
              </div>
            </form>

            {scoreResult && (
              <div className="surface-subtle stack-sm">
                <div className="row-between">
                  <div className="row-wrap">
                    <span
                      className={`tag ${
                        scoreResult.risk_tier === 'Low'
                          ? 'tag-teal'
                          : scoreResult.risk_tier === 'High'
                          ? 'tag-warm'
                          : 'tag-gold'
                      }`}
                    >
                      {scoreResult.risk_tier}
                    </span>
                    <strong style={{ fontSize: '15px' }}>
                      PD Score: {scoreResult.pd_percent}%
                    </strong>
                    <span className="muted mono" style={{ fontSize: '11.5px' }}>
                      HITL Band {Math.round(scoreResult.hitl_band[0] * 100)}%–{Math.round(scoreResult.hitl_band[1] * 100)}%
                    </span>
                  </div>
                  <span className="tag tag-navy">{scoreResult.recommended_action}</span>
                </div>
                <p style={{ fontSize: '13.5px', lineHeight: 1.6 }}>
                  {scoreResult.explanation_memo.replaceAll('**', '').replaceAll('`', '')}
                </p>
                <div className="row-wrap" style={{ gap: '6px' }}>
                  {scoreResult.contributions.map((c) => (
                    <span
                      key={c.key}
                      className={`tag mono ${c.log_odds_contribution >= 0 ? 'tag-warm' : 'tag-teal'}`}
                      style={{ fontSize: '11px' }}
                    >
                      {c.key}: {c.log_odds_contribution >= 0 ? '+' : ''}{c.log_odds_contribution}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </section>

          {model?.model_card && (
            <section className="surface">
              <div className="row-wrap" style={{ marginBottom: '8px' }}>
                <ShieldCheck size={16} color="#0f5c4d" />
                <h3 className="card-title" style={{ marginBottom: 0 }}>
                  Governance Model Card ({model.model_card.model_name})
                </h3>
              </div>
              <p className="secondary" style={{ fontSize: '13px', marginBottom: '10px' }}>
                <strong>Alignment:</strong> {model.model_card.governance_alignment}
              </p>
              <div className="grid-2" style={{ fontSize: '13px' }}>
                <div>
                  <div className="kpi-label" style={{ marginBottom: '5px' }}>Prohibited Uses</div>
                  <ul style={{ paddingLeft: '18px', color: 'var(--ink-secondary)' }}>
                    {model.model_card.prohibited_uses.map((p) => (
                      <li key={p} style={{ marginBottom: '3px' }}>{p}</li>
                    ))}
                  </ul>
                </div>
                <div>
                  <div className="kpi-label" style={{ marginBottom: '5px' }}>Monitoring Triggers</div>
                  <ul style={{ paddingLeft: '18px', color: 'var(--ink-secondary)' }}>
                    {model.model_card.monitoring_triggers.map((t) => (
                      <li key={t} style={{ marginBottom: '3px' }}>{t}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </section>
          )}
        </div>
      </div>
    </div>
  );
}
