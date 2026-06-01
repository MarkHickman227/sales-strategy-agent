(function () {
  const metrics = window.SSEA_METRICS || [];
  const canvas = document.getElementById("metricsChart");
  if (!canvas || !metrics.length) return;

  const ctx = canvas.getContext("2d");
  const width = canvas.width;
  const height = canvas.height;
  const padding = 40;
  const values = metrics.map((m) => m.reply_rate).reverse();
  const max = Math.max(...values, 0.1);

  ctx.strokeStyle = "#2563eb";
  ctx.lineWidth = 2;
  ctx.beginPath();
  values.forEach((value, index) => {
    const x = padding + (index * (width - padding * 2)) / Math.max(values.length - 1, 1);
    const y = height - padding - (value / max) * (height - padding * 2);
    if (index === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();
})();
