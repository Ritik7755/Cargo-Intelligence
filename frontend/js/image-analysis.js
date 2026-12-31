
let selected;

function choose(file) {
  if (!file || $('analyze').dataset.busy) return;

  selected = null;
  $('analyze').disabled = true;
  $('preview').hidden = true;

  if (!/\.(jpe?g|png|webp)$/i.test(file.name)) {
    return showError(
      $('imageResult'),
      new Error('Choose a JPG, JPEG, PNG or WEBP image.')
    );
  }

  selected = file;

  URL.revokeObjectURL($('preview').src);
  $('preview').src = URL.createObjectURL(file);
  $('preview').hidden = false;
  $('analyze').disabled = false;

  $('imageResult').innerHTML =
    '<p class="muted">Ready to analyze.</p>';
}

$('file').onchange = e => choose(e.target.files[0]);

['dragover', 'dragleave', 'drop'].forEach(type => {
  $('drop').addEventListener(type, e => {
    e.preventDefault();
    $('drop').classList.toggle('over', type === 'dragover');

    if (type === 'drop') {
      choose(e.dataTransfer.files[0]);
    }
  });
});

$('analyze').onclick = async () => {
  const btn = $('analyze');
  const out = $('imageResult');
  const body = new FormData();

  if (!selected) return;

  body.append('file', selected);

  btn.disabled = true;
  btn.dataset.busy = '1';
  btn.textContent = 'Analyzing…';

  out.innerHTML = '<p>Uploading and analyzing…</p><progress></progress>';

  try {
    const d = await request('/analyze', {
      method: 'POST',
      body
    });

    // Extract Gemini result from nested response
    const analysis = d.damage_analysis;

    if (!analysis) {
      throw new Error('Damage analysis was missing from the API response.');
    }

    // Create consistent object for dashboard and history
    const r = {
      filename: d.filename,
      storage_path: d.storage_path,
      damage_category: analysis.damage_category,
      severity_level: analysis.severity_level,
      prediction_confidence: analysis.prediction_confidence,
      inspection_recommendation: analysis.inspection_recommendation,
      database_saved: d.database_saved
    };

    store.add('images', r);

    const c = r.prediction_confidence;
    const conf = typeof c === 'number'
      ? `${Math.round(c <= 1 ? c * 100 : c)}%`
      : c;

    out.innerHTML = `
      <h2>${esc(r.damage_category)}</h2>
      ${badge(r.severity_level)}
      <dl>
        <dt>AI-reported confidence</dt>
        <dd>
          ${esc(conf)}
          <br>
          <small>An AI estimate, not independently calibrated accuracy.</small>
        </dd>

        <dt>Recommendation</dt>
        <dd>${esc(r.inspection_recommendation)}</dd>

        <dt>Filename</dt>
        <dd>${esc(r.filename)}</dd>

        <dt>Storage path</dt>
        <dd>${esc(r.storage_path)}</dd>

        <dt>Database saved</dt>
        <dd>${saved(r.database_saved)}</dd>
      </dl>
    `;

  } catch (e) {
    showError(out, e);

  } finally {
    delete btn.dataset.busy;
    btn.disabled = false;
    btn.textContent = 'Analyze cargo';
  }
};
