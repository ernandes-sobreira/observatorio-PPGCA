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

const fontesFormacao = {
  30: ['Conferência de identidade ainda aberta para este DOI.', []],
  126: ['A editora e a dissertação institucional registram o mesmo nome completo. O resultado de seleção do PPGCA documenta a candidatura ao doutorado. A condição acadêmica na data do artigo exige confirmação própria.', [['Dissertação institucional', 'https://arquivos-sigaa.unemat.br/arquivos/2023123094b9d51346085c4f5e1ccd456/Dissertac807a771o_Isabela_FC.pdf'], ['Resultado da seleção', 'https://cms.unemat.br/download/documentos/bloco-documento-arquivo/uRGKP9VVa3eKAa4QAmJ5xo8D0YpzORoMK6MJANWa/Divulgacao-do-Resultado-Final-Preliminar-Turma-2026-Retificado.pdf']]],
  155: ['A editora informa o mesmo ORCID para a autora deste artigo e do DOI terminado em 18693. Falta documentar a ligação do ORCID com a grafia completa do cadastro.', [['ORCID', 'https://orcid.org/0009-0009-2592-8941'], ['Outro registro da editora', 'https://ojs.ufgd.edu.br/rbclima/article/view/18693']]],
  216: ['O PDF da editora fornece um contato institucional associado à grafia abreviada. O cadastro PPGCA registra a grafia completa. A confirmação pode ser feita por identificador ou registro acadêmico que ligue as grafias.', [['PDF da editora', 'https://ojs.ufgd.edu.br/rbclima/article/download/18693/11014/71117'], ['Cadastro público PPGCA', 'https://caceres.unemat.br/faculdades/facab/stricto/ppgca/discentes']]],
  230: ['O SIGAA registra defesa em 07/09/2021 e a orientação de Ernandes. Uma publicação sobre o tema da dissertação apresenta a grafia com sobrenome adicional e ORCID. Conferir o identificador também no artigo de 2025 para fechar a atribuição.', [['Defesas do PPGCA', 'https://sigaa.unemat.br/sigaa/public/programa/defesas.jsf?id=655'], ['Artigo relacionado à dissertação', 'https://periodicos.unievangelica.edu.br/index.php/fronteiras/article/view/6450']]],
  288: ['A indexação bibliográfica usa a grafia abreviada e o SIGAA registra o sobrenome adicional. A ligação entre as duas grafias permanece em conferência.', [['PubMed', 'https://pubmed.ncbi.nlm.nih.gov/39779615/'], ['Defesas do PPGCA', 'https://sigaa.unemat.br/sigaa/public/programa/defesas.jsf?id=655']]]
};

const prioridadeAnterior = priorityPane;
priorityPane = function () {
  const casos = REV.authorReview;
  const pessoas = new Set(casos.map(m => m.studentId)).size;
  return prioridadeAnterior().replace(
    /(<h2>Formação e autoria<\/h2>)\s*<p>[\s\S]*?<\/p>/,
    (_, titulo) => titulo + '<p>' + casos.length + ' registros de publicação × pessoa, de ' + pessoas
      + ' pessoas, têm conferência de identidade ou vínculo acadêmico em aberto. A situação na data da publicação exige documentação própria.</p>'
      + '<button class="link" data-tab="Auditoria">Conferir casos, DOI e fontes</button>'
  );
};

const auditoriaAnterior = auditPaneV3;
auditPaneV3 = function () {
  return auditoriaAnterior().replace(/<h3>Casos que ainda exigem vínculo documental entre grafias<\/h3>[\s\S]*?(?=<a class="pill-btn" href="auditoria-autorias.json")/,
    '<h3>Revisão de formação e autoria · 03/12/2026</h3>'
    + '<p>A identificação do autor, a situação acadêmica na publicação e a orientação são verificações distintas. As evidências abaixo estão em revisão e os indicadores usam a base validada anterior.</p>'
    + '<div class="tw"><table><thead><tr><th>Pessoa no cadastro</th><th>Publicação</th><th>Evidência e pendência</th></tr></thead><tbody>'
    + REV.authorReview.map(m => {
      const [nota, fontes] = fontesFormacao[m.articleId] || [m.motivo, []];
      const doi = artMap.get(m.articleId)?.doi || m.doi;
      const links = [...(doi ? [['DOI', 'https://doi.org/' + doi]] : []), ...fontes];
      return '<tr><td>' + esc(m.studentName) + '</td><td><button class="link" data-art="' + esc(m.articleId) + '">'
        + esc(artMap.get(m.articleId)?.title || m.articleId) + '</button></td><td>' + esc(nota)
        + '<div class="meta">' + links.map(([texto, url]) => '<a href="' + safeUrl(url) + '" target="_blank" rel="noopener">' + esc(texto) + '</a>').join(' · ')
        + '</div></td></tr>';
    }).join('') + '</tbody></table></div>'
  ).replace('Seis vínculos entre grafias de autores e nomes acadêmicos aguardam comprovação de identidade.', 'Os casos acima precisam de confirmação de identidade ou de situação acadêmica antes de entrar nos indicadores.');
};
