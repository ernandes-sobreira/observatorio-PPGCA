function resumoEstrategico() {
  const artigos = scoped();
  const destaques = artigos
    .filter(a => a.doi && a.intUnemat && exactArtIds.has(a.id))
    .sort((a, b) => b.faculty_keys.length - a.faculty_keys.length || b.date.localeCompare(a.date))
    .slice(0, 3);
  const equipeVerificada = tipo => [...projectData(tipo)]
    .filter(p => p.teamAudit?.verified && p.graphEligible !== false)
    .sort((a, b) => b.graphPeople.length - a.graphPeople.length || a.id.localeCompare(b.id))[0];
  const projetos = ['Pesquisa', 'Extensão'].map(tipo => {
    const p = equipeVerificada(tipo);
    return p ? `<li><button class="link" data-tab="${tipo}" data-project-open="${esc(p.id)}">${esc(p.title)}</button> <span class="meta">${p.graphPeople.length} participantes registrados</span></li>` : '';
  }).join('');
  const pontes = artigos.filter(a => a.ponte_estrita).length;
  const semOferta = artigos.filter(a => !a.lines_recalculadas.length).length;
  return `<section class="panel" aria-label="Resumo estratégico"><h2>Resumo estratégico</h2>
    <div class="grid2">
      <section class="panel soft"><h3>Forças</h3>
        <strong>Publicações em destaque</strong><p class="meta">DOI, afiliação estrangeira com UNEMAT e autoria discente ou de egresso identificada. Ordem por número de docentes do programa e data.</p>
        ${destaques.length ? `<ul>${destaques.map(a => `<li><button class="link" data-art="${a.id}">${esc(a.title)}</button></li>`).join('')}</ul>` : '<p>Sem publicações que atendam aos critérios no recorte.</p>'}
        <strong>Projetos e ações em destaque</strong><p class="meta">Maior equipe documentada em pesquisa e em extensão na base.</p><ul>${projetos}</ul>
      </section>
      <section class="panel"><h3>Fraquezas</h3><p>${pontes} publicações aproximam docentes com oferta exclusiva em linhas opostas. Em ${semOferta}, nenhum autor identificado tem linha associada pelo edital de 2026.</p><button class="link" data-tab="Linhas">Conferir as publicações por linha</button></section>
      <section class="panel"><h3>Oportunidades</h3><p>Articular água, clima e saúde em projetos com docentes das duas linhas. Usar as colaborações internacionais com autoria discente como ponto de partida para coorientações e propostas conjuntas.</p><button class="link" data-tab="Prioridades">Ver prioridades</button></section>
      <section class="panel"><h3>Ameaças</h3><p>Descontinuidade de financiamento para monitoramento de longo prazo e instabilidade das fontes públicas que documentam as equipes. São riscos estratégicos a acompanhar.</p><button class="link" data-tab="Atualização">Ver cobertura e fontes</button></section>
    </div></section>`;
}

const homeComIndicadores = home;
home = function () {
  return homeComIndicadores()
    .replace('<div class="grid2"><section class="panel"><div class="section-head"><h2>Temas da produção', resumoEstrategico() + '<div class="grid2"><section class="panel"><div class="section-head"><h2>Temas da produção')
    .replace(/<section class="panel"><h2>O que a rede indica<\/h2>[\s\S]*?<\/section>$/, '');
};

function publicacoesComAutores(artigos) {
  return artigos.map(a => {
    const docentes = a.faculty_keys.map(key => facMap.get(key)).filter(Boolean);
    const nomes = docentes.map(f => {
      const linha = f.lines2026.length ? `Linha ${f.lines2026.join(' e ')}` : 'linha a confirmar';
      return `${docButton(f.key)} <span class="meta">(${linha})</span>`;
    }).join(' · ');
    return `<article class="paper"><b><button class="link" data-art="${a.id}">${esc(a.title)}</button></b>
      <p>${nomes || 'Nenhum docente associado no cadastro do painel.'}</p>
      ${a.identidade_alerta ? '<p class="data-note">Registro com alerta de identidade de autoria.</p>' : ''}
      <details><summary>Todos os autores</summary><p>${esc(a.authors || 'Autoria indisponível na base')}</p></details></article>`;
  }).join('') || '<p>Nenhuma publicação neste recorte.</p>';
}

const linhasComEdital = linesPane;
linesPane = function () {
  const artigos = scoped();
  const duas = artigos.filter(a => a.lines_recalculadas.includes('I') && a.lines_recalculadas.includes('II'));
  const pontes = duas.filter(a => a.ponte_estrita);
  const semOferta = artigos.filter(a => !a.lines_recalculadas.length);
  const cards = stat(artigos.filter(a => a.lines_recalculadas.join(';') === 'I').length, 'Só Linha I na autoria')
    + stat(artigos.filter(a => a.lines_recalculadas.join(';') === 'II').length, 'Só Linha II na autoria')
    + stat(duas.length, 'I e II representadas na autoria', `${pontes.length} com docentes distintos de linhas exclusivas opostas. ${duas.length - pontes.length} por autoria com oferta nas duas linhas, sem esse par de docentes.`)
    + stat(semOferta.length, 'Linha dos autores a confirmar', 'A base disponível ainda não informa a linha desses autores.');
  const revisao = `<section class="panel"><h2>Autores das publicações com as duas linhas (${duas.length})</h2>
    <h3>Docentes de linhas exclusivas opostas (${pontes.length})</h3>${publicacoesComAutores(pontes)}
    <h3>Autoria com oferta nas duas linhas (${duas.length - pontes.length})</h3>${publicacoesComAutores(duas.filter(a => !a.ponte_estrita))}</section>
    <section class="panel"><h2>Autores com linha a confirmar (${semOferta.length})</h2>${publicacoesComAutores(semOferta)}</section>`;
  return linhasComEdital()
    .replace(/<div class="grid4">[\s\S]*?<div class="public-alert">/, `<p class="data-note">A contagem cruza a autoria com a oferta de orientação de 2026. Ela descreve as linhas representadas pelos autores, sem classificar o tema de cada publicação.</p><div class="grid4">${cards}</div><div class="public-alert">`)
    .replace('<div class="grid2"><section class="panel"><h2>I ·', revisao + '<div class="grid2"><section class="panel"><h2>I ·')
    .replace(/<section class="panel"><h2>Pontes entre professores de linhas opostas<\/h2>[\s\S]*?<\/section>/, '');
};

const prioridadeFormacaoAnterior = priorityPane;
priorityPane = function () {
  return prioridadeFormacaoAnterior().replace(
    /(<h2>Formação e autoria<\/h2>)<p>[\s\S]*?<\/p>/,
    '$1<p>Os seis casos de grafia desta revisão foram atribuídos. A situação acadêmica na data do artigo e a orientação seguem os registros disponíveis.</p><button class="link" data-tab="Auditoria">Ver as atribuições e os DOI</button>'
  );
};

const auditoriaFormacaoAnterior = auditPaneV3;
auditPaneV3 = function () {
  const validados = REV.resolvedAuthorReview.filter(m => m.evidence?.startsWith('Atribuição ao PPGCA confirmada'));
  const linhas = validados.map(m =>
    '<tr><td>' + esc(m.studentName) + '</td><td><button class="link" data-art="' + esc(m.articleId) + '">'
    + esc(artMap.get(m.articleId)?.title || m.articleId) + '</button></td><td><a href="'
    + safeUrl('https://doi.org/' + m.doi) + '" target="_blank" rel="noopener">DOI</a></td></tr>').join('');
  return auditoriaFormacaoAnterior()
    .replace(/<h3>Casos que ainda exigem vínculo documental entre grafias<\/h3>[\s\S]*?(?=<a class="pill-btn" href="auditoria-autorias.json")/,
      '<h3>Atribuições validadas em 03/12/2026</h3><p>Seis vínculos de autoria de quatro pessoas incorporados aos indicadores, com confirmação de Ernandes Sobreira Oliveira Junior.</p><div class="tw"><table><thead><tr><th>Pessoa no cadastro</th><th>Publicação</th><th>Fonte</th></tr></thead><tbody>' + linhas + '</tbody></table></div>')
    .replace('<li>Seis vínculos entre grafias de autores e nomes acadêmicos aguardam comprovação de identidade.</li>', '');
};

const atualizacaoAnterior = updatePaneV3;
updatePaneV3 = function () {
  const run = REV.bibliographyRun;
  if (!run) return atualizacaoAnterior();
  const r = run.resumo;
  const n = run.redes;
  const date = run.data.split('-').reverse().join('/');
  const updates = run.incorporados.map(a => '<li><button class="link" data-art="' + esc(a.id)
    + '">' + esc(a.title) + '</button> · <a href="' + safeUrl('https://doi.org/' + a.doi) + '">DOI</a></li>').join('');
  const review = `<section class="panel"><h2>Produção bibliográfica · ${date}</h2>
    <p>Busca desde janeiro de 2025. ${r.perfis} integrantes no universo de consulta, com resultados para ${r.openalex} no OpenAlex, buscas concluídas para ${r.crossref} no Crossref e páginas de produção recuperadas para ${r.sigaa} no SIGAA.</p>
    <p>${r.candidatos} DOIs fora do acervo ainda exigem revisão. ${r.metadadosCrossref} de ${r.metadadosCrossrefConsultados} consultas diretas ao Crossref retornaram metadados. Os resultados por pessoa e as lacunas estão no arquivo de auditoria.</p>
    <h3>Publicações incorporadas</h3><ul>${updates}</ul>
    <a class="pill-btn" href="revisao-bibliografica-2026-12-03.json" download>Baixar cobertura e pendências</a>
    <a class="pill-btn" href="auditoria-artigos.csv" download>Baixar catálogo auditado</a></section>
    <section class="panel"><h2>Pesquisa e extensão · ${date}</h2><p>${n.pesquisa} códigos de pesquisa e ${n.extensao} ações observados nas listagens. ${n.fichasVerificadas} de ${n.fichasConsultadas} fichas de extensão verificadas nesta revisão. ${n.perfisComLacunas} perfis com lacunas de acesso ou listagem. A última evidência válida foi preservada.</p><p>Ações acrescentadas com ficha nominal: ${esc(n.acoesNovas.join(', ') || 'nenhuma')}.</p></section>`;
  return atualizacaoAnterior()
    .replace('Pesquisa e extensão consultadas em 01/12/2026', 'Método e referência de 01/12/2026')
    .replace('Consulta pública mais recente: 01/12/2026.', 'A coleta de referência anterior ocorreu em 01/12/2026.')
    .replace('A rotina mensal configurada cobre pesquisa e extensão; artigos e vínculos discentes ainda dependem de rotinas próprias de conferência.', 'A rotina mensal cobre artigos, pesquisa e extensão. Os vínculos acadêmicos são conferidos em fontes próprias.')
    .replace('<section class="panel">', review + '<section class="panel">');
};
const kpisAntesDaRevisaoBibliografica = kpis;
kpis = function () {
  kpisAntesDaRevisaoBibliografica();
  const first = document.querySelector('#kpis .kpi strong');
  if (first) first.textContent = allAuditArticles.length;
};
