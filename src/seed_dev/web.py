"""Página-objeto do ARA 778: a bandeja de mudas da sementeira.

Cada tabela é uma fileira de células de terra na bandeja, com etiqueta
espetada (nome + contagem) e mudinhas brotando; o formulário é o pacote
de sementes (schema JSON) que o jardineiro despeja na bandeja.
HTML/CSS/JS inline, sem CDN, 100% offline.
"""
from .core import schema_demo_json


def pagina_html():
    return _PAGINA.replace("__SCHEMA_DEMO__",
                           schema_demo_json().replace("&", "&amp;")
                           .replace("<", "&lt;").replace(">", "&gt;"))


_PAGINA = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 778 · Seed de Desenvolvimento — a bandeja de mudas</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family: Georgia, 'Times New Roman', serif; color:#2f3e2c;
         background: linear-gradient(#cfe3d2 0 300px, #a8c3a2 300px 100%); }
  .estufa { position:relative; padding:34px 24px 10px; overflow:hidden;
            background: repeating-linear-gradient(90deg, rgba(255,255,255,.35) 0 3px, transparent 3px 120px),
                        linear-gradient(#b9d8c5, #dcefe0); }
  .letreiro { max-width:640px; margin:0 auto; background:#fdf8ec; border:3px solid #5c4a2f;
              border-radius:6px; padding:16px 24px 12px; text-align:center;
              box-shadow:0 6px 14px rgba(60,50,30,.25); transform:rotate(-.6deg); }
  .letreiro h1 { margin:0; font-size:30px; }
  .letreiro h1 small { display:block; font-size:13px; letter-spacing:.24em; color:#2c6e49;
                       text-transform:uppercase; }
  .letreiro p { margin:8px 0 2px; font-style:italic; font-size:16px; }
  main { max-width:980px; margin:0 auto; padding:26px 24px 56px; }
  /* a bandeja: moldura de madeira, células de terra */
  .bandeja { background: repeating-linear-gradient(0deg,#8a6b45 0 14px,#7d5f3c 14px 16px);
             border:6px solid #5c4a2f; border-radius:10px; padding:20px 18px 14px;
             box-shadow:0 10px 22px rgba(50,38,20,.35); }
  .fileira { position:relative; margin:0 0 22px; }
  .fileira:last-child { margin-bottom:6px; }
  .etiqueta { position:absolute; top:-14px; left:8px; z-index:2; background:#fdf8ec;
              border:2px solid #5c4a2f; border-radius:3px; padding:2px 12px;
              font-family:ui-monospace,Menlo,monospace; font-size:14px;
              transform:rotate(-2deg); box-shadow:0 2px 4px rgba(50,38,20,.3); }
  .etiqueta::after { content:""; position:absolute; left:50%; top:100%; width:4px; height:16px;
                     background:#c9b48a; }
  .celulas { display:flex; flex-wrap:wrap; gap:7px; padding-top:16px; }
  .celula { width:54px; height:54px; border-radius:6px; position:relative;
            background: radial-gradient(circle at 30% 70%, #5d4630 2px, transparent 3px),
                        radial-gradient(circle at 70% 40%, #5d4630 2px, transparent 3px),
                        linear-gradient(#4a3728,#3a2b1f);
            box-shadow: inset 0 3px 6px rgba(0,0,0,.55); }
  .muda { position:absolute; left:50%; bottom:12px; width:4px; height:22px; margin-left:-2px;
          background:#4c956c; border-radius:2px; }
  .muda::before, .muda::after { content:""; position:absolute; top:-4px; width:16px; height:10px;
          background:#74c69d; border-radius:0 10px 0 10px; }
  .muda::before { right:2px; transform:rotate(-28deg); }
  .muda::after { left:2px; transform:scaleX(-1) rotate(-28deg); }
  .placar { display:flex; gap:14px; flex-wrap:wrap; margin:18px 0 4px; }
  .placa { background:#fdf8ec; border:2px solid #5c4a2f; border-radius:6px;
           padding:8px 16px; font-size:16px; }
  .placa b { font-size:22px; }
  .ok { color:#2c6e49; } .ruim { color:#b3261e; }
  h2 { font-size:23px; margin:32px 0 10px; }
  /* pacote de sementes = formulário */
  .pacote { background:linear-gradient(#f6e7c8,#ecd9ae); border:3px dashed #8a6b45;
            border-radius:8px; padding:18px; }
  .pacote label { font-size:14px; letter-spacing:.08em; text-transform:uppercase; }
  .pacote textarea { width:100%; height:240px; margin-top:8px;
            font-family:ui-monospace,Menlo,monospace; font-size:13px; padding:12px;
            border:2px solid #8a6b45; border-radius:4px; background:#fdf8ec; color:#2f3e2c; }
  .acoes { display:flex; gap:14px; align-items:center; margin-top:14px; flex-wrap:wrap; }
  .acoes input { width:90px; padding:9px; font-size:16px; border:2px solid #8a6b45;
                 border-radius:6px; background:#fdf8ec; }
  button { font-family:inherit; font-size:17px; cursor:pointer; border-radius:6px;
           padding:10px 24px; border:2px solid #2f3e2c; background:#2c6e49; color:#fdf8ec; }
  button:hover { background:#22573a; }
  pre.sql { background:#2f3e2c; color:#d8f3dc; border-radius:8px; padding:16px;
            overflow:auto; max-height:320px; font-size:12.5px; line-height:1.5; }
  footer { text-align:center; padding:0 20px 34px; font-style:italic; }
</style>
</head>
<body>
<header class="estufa">
  <div class="letreiro">
    <h1><small>ARA 778 · sementeira</small>Seed de Desenvolvimento</h1>
    <p>Banco de dev com dados realistas: cada tabela é uma fileira da bandeja,
       cada linha uma mudinha — com etiqueta, ordem de plantio e raiz (FK) conferida.</p>
  </div>
</header>
<main>
  <section class="bandeja" id="bandeja" aria-label="Bandeja de mudas com as tabelas do seed"></section>
  <div class="placar" id="placar"></div>

  <h2>Pacote de sementes — semeie o seu schema</h2>
  <div class="pacote">
    <label for="schema">Schema JSON (tabelas, colunas tipadas, fk com ref)</label>
    <textarea id="schema" spellcheck="false">__SCHEMA_DEMO__</textarea>
    <div class="acoes">
      <label for="seed">Seed <input id="seed" type="number" value="42"></label>
      <button id="semear" type="button">Semear a bandeja</button>
      <span id="aviso" role="status"></span>
    </div>
  </div>

  <h2>SQL colhido (INSERTs na ordem de semeadura)</h2>
  <pre class="sql" id="sql">carregando a demo…</pre>
</main>
<footer>ARA 778 roda só na sua máquina (127.0.0.1:7780). Dados fictícios
  (@exemplo.dev) para desenvolvimento — nunca semeie em produção.</footer>
<script>
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"]/g, c =>
  ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function renderizar(rel) {
  $('bandeja').innerHTML = rel.ordem.map(nome =>
    '<div class="fileira"><span class="etiqueta">' + esc(nome) + ' · ' +
    rel.contagens[nome] + ' mudas</span><div class="celulas">' +
    rel.tabelas[nome].map(linha =>
      '<div class="celula" title="' + esc(Object.entries(linha)
        .map(([k,v]) => k + '=' + v).join(', ')) +
      '"><span class="muda"></span></div>').join('') +
    '</div></div>').join('');
  const integ = rel.integridade;
  $('placar').innerHTML =
    '<span class="placa"><b>' + rel.total_linhas + '</b> linhas</span>' +
    '<span class="placa">ordem: <b>' + rel.ordem.map(esc).join(' → ') + '</b></span>' +
    '<span class="placa">integridade: <b class="' + (integ.ok ? 'ok' : 'ruim') + '">' +
    (integ.ok ? 'OK ✓' : 'QUEBRADA ✗') + '</b> (' + integ.verificacoes +
    ' verificações)</span>' +
    '<span class="placa">seed <b>' + rel.seed + '</b></span>';
  $('sql').textContent = rel.sql;
}
fetch('/api/demo').then(r => r.json()).then(renderizar)
  .catch(() => { $('sql').textContent = 'Não consegui falar com a API local.'; });
$('semear').addEventListener('click', () => {
  let schema;
  try { schema = JSON.parse($('schema').value); }
  catch (e) { $('aviso').textContent = 'JSON inválido: ' + e.message; return; }
  $('aviso').textContent = 'semeando…';
  fetch('/api/gerar', { method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({ schema: schema, seed: Number($('seed').value) }) })
    .then(r => r.json()).then(rel => {
      if (rel.erro) { $('aviso').textContent = rel.erro; return; }
      $('aviso').textContent = 'bandeja semeada: ' + rel.total_linhas + ' linhas.';
      renderizar(rel);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }).catch(() => { $('aviso').textContent = 'Falha ao chamar a API local.'; });
});
</script>
</body>
</html>
"""
