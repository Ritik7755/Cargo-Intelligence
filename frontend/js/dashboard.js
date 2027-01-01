const CATEGORIES = [
  'No Visible Damage',
  'Dented Packaging',
  'Torn Packaging',
  'Broken Packaging',
  'Water Damage',
  'Crushed Packaging',
  'Leakage/Spillage',
  'Other Visible Damage'
];

const charts = {};

function table(heads, rows) {
  if (!rows.length) {
    return '<p class="muted">No saved records found.</p>';
  }

  return `
    <div class="scroll">
      <table>
        <tr>${heads.map(h => `<th>${h}</th>`).join('')}</tr>
        ${rows.map(r => `
          <tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>
        `).join('')}
      </table>
    </div>
  `;
}

function draw(id, type, labels, data, colors) {
  if (!window.Chart) return;

  charts[id]?.destroy();

  charts[id] = new Chart($(id), {
    type,
    data: {
      labels,
      datasets: [{
        label: 'Count',
        data,
        backgroundColor: colors
      }]
    },
    options: {
      maintainAspectRatio: false,
      indexAxis: type === 'bar' ? 'y' : 'x',
      plugins: {
        legend: { display: type !== 'bar' }
      },
      scales: type === 'bar'
        ? { x: { beginAtZero: true, ticks: { precision: 0 } } }
        : {}
    }
  });
}

function formatDate(value) {
  if (!value) return '—';

  const date = new Date(value);

  return isNaN(date.getTime())
    ? '—'
    : date.toLocaleString();
}
async function renderDashboard() {

  // Show loading message while the backend wakes up
  $('stats').innerHTML = `
    <div class="card">
      <strong>Waking up Cargo Intelligence...</strong>
      <p class="muted">
        Connecting to the server. This may take a few seconds.
      </p>
    </div>
  `;

  try {
    // Fetch permanent records from Supabase through FastAPI
    const [imageData, riskData] = await Promise.all([
      request('/history/images'),
      request('/history/risks')
    ]);

    const images = imageData.records || [];
    const risks = riskData.records || [];

    const count = levelName =>
      risks.filter(r =>
        level(r.risk_level) === levelName
      ).length;

    const damaged = images.filter(
      i => i.damage_category !== 'No Visible Damage'
    ).length;

    $('stats').innerHTML = [
      ['Inspections', images.length],
      ['Damaged shipments', damaged],
      ['Low risk', count('low')],
      ['Medium risk', count('medium')],
      ['High risk', count('high')]
    ]
      .map(([k, v]) =>
        `<div class="card">${k}<strong>${v}</strong></div>`
      )
      .join('');

    draw(
      'riskChart',
      'doughnut',
      ['Low', 'Medium', 'High'],
      ['low', 'medium', 'high'].map(count),
      ['#2e9e5b', '#e8b80c', '#e8741c']
    );

    draw(
      'damageChart',
      'bar',
      CATEGORIES,
      CATEGORIES.map(category =>
        images.filter(i => i.damage_category === category).length
      ),
      '#0fa3b1'
    );

    $('recent').innerHTML = table(
      ['Time', 'File', 'Damage', 'Severity'],
      images.slice(0, 5).map(i => [
        esc(formatDate(i.created_at)),
        esc(i.filename),
        esc(i.damage_category),
        badge(i.severity_level)
      ])
    );

  } catch (error) {
    $('stats').innerHTML = '';
    $('recent').innerHTML = '';
    showError($('stats'), error);
  }
}