async function renderHistory() {

  $('histImages').innerHTML = `
    <p class="muted">Connecting to the server and loading saved inspections...</p>
  `;

  $('histRisks').innerHTML = `
    <p class="muted">Loading saved risk predictions...</p>
  `;

  try {
    // Get permanent inspection and risk records from the backend
    const [imageData, riskData] = await Promise.all([
      request('/history/images'),
      request('/history/risks')
    ]);

    const images = imageData.records || [];
    const risks = riskData.records || [];

    $('histImages').innerHTML = table(
      ['Time', 'File', 'Damage', 'Severity', 'Saved'],
      images.map(i => [
        esc(formatDate(i.created_at)),
        esc(i.filename),
        esc(i.damage_category),
        badge(i.severity_level),
        'Yes'
      ])
    );

    $('histRisks').innerHTML = table(
      ['Time', 'Category', 'Risk', 'Score', 'Saved'],
      risks.map(r => [
        esc(formatDate(r.created_at)),
        esc(r.cargo_input?.category),
        badge(r.risk_level),
        esc(r.risk_score),
        'Yes'
      ])
    );

  } catch (error) {
    showError($('histImages'), error);
    showError($('histRisks'), error);
  }
}