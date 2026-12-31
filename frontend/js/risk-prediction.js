$('riskForm').onsubmit = async e => {
  e.preventDefault();
  const form = e.target, out = $('riskResult'), btn = form.querySelector('button');
  const body = Object.fromEntries(new FormData(form));
  for (const k in body) body[k] = body[k].trim();
  if (Object.values(body).some(v => !v)) return showError(out, new Error('Fill in every field.'));
  ['weight_kg','volume_m3','distance_km','previous_damages'].forEach(k => body[k] = Number(body[k]));
  btn.disabled = true; btn.textContent = 'Predicting…'; out.innerHTML = '<progress></progress>';
  try {
    const d = await request('/predict-risk', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    // Adjust these names if your backend's response keys differ.
    const r = { category: body.category, risk_level: d.risk_level, risk_score: d.risk_score,
      precautions: d.recommended_precautions ?? d.precautions ?? d.recommendations, database_saved: d.database_saved };
    store.add('risks', r);
    out.innerHTML = `<h2>Risk level</h2>${badge(r.risk_level)}<dl><dt>Risk score</dt><dd>${esc(r.risk_score)}</dd></dl>
      <h2>Recommended precautions</h2><ul>${[r.precautions ?? 'None returned'].flat().map(p => `<li>${esc(p)}</li>`).join('')}</ul>
      <p>Database saved: ${saved(r.database_saved)}</p>`;
  } catch (err) { showError(out, err); }
  btn.disabled = false; btn.textContent = 'Predict risk';
};
