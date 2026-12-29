// Digita os comandos do terminal. Sem JS ou com movimento reduzido, o texto já está no HTML.
(function () {
  const term = document.getElementById('term');
  if (!term || matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const wait = ms => new Promise(resolve => setTimeout(resolve, ms));
  const rows = Array.from(term.children);
  rows.forEach(row => { row.style.visibility = 'hidden'; });

  (async () => {
    await wait(400);
    for (const row of rows) {
      const cmd = row.querySelector('.cmd');
      const text = cmd ? cmd.textContent : '';
      if (cmd) cmd.textContent = '';
      row.style.visibility = '';
      for (const char of text) {
        cmd.textContent += char;
        await wait(45);
      }
      await wait(250);
    }
  })();
})();
