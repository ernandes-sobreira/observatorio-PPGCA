# Observatório Científico PPGCA UNEMAT

Painel para análise estratégica de publicações, coautorias, pesquisa, extensão e internacionalização.

**Idealizado por ERNANDES SOBREIRA e WILKINSON LÁZARO para fins de análise estratégica do programa.**

Versão de referência: 1.1.0 — 12/11/2026.

## Arquivos

- `index.html`: painel com código e fotografia dos dados incorporados. Abra em um navegador ou hospede em GitHub Pages.
- `scripts/coletar_sigaa_publico.py`: coletor de pesquisa e extensão; Python 3, apenas biblioteca padrão, sem login ou API institucional.
- `dados/base-inicial-2026-11-12.json`: coleta inicial com fontes, datas, hashes e lacunas.
- `METODO.md`: regras de construção e limites das redes.
- `observatorio-ppgca-codigo-v1.1.0.zip`: versão congelada do código; resumo em `SHA256SUMS.txt`.

## Executar coleta

```sh
python3 scripts/coletar_sigaa_publico.py --output dados/coletas/AAAA-MM-DD
```

A execução consulta a equipe do programa, segue as páginas individuais e extrai códigos institucionais. Produz coleta.json e evidências HTML. Não altera automaticamente o painel nem publica arquivos. A agenda mensal assistida do ChatGPT é independente deste repositório; hospedar o HTML não ativa o coletor.

O link institucional de Wilkinson estava incorreto em 12/11/2026. Há uma resolução explícita para o perfil público confirmado, que continua sujeito à validação do nome em cada coleta.

## Estado da base

Coleta inicial executada em 12/11/2026: 98 códigos de pesquisa, 286 ações de extensão. Cobertura parcial: páginas sem link ou sem registros extraíveis não equivalem a ausência de projetos. Datas de cadastro não comprovam execução atual. Equipes nominais de extensão preservadas da coleta anterior ainda exigem revalidação.

## Preservação e registro

O pacote e seu SHA-256 permitem identificar esta versão. Guarde o arquivo original sem alterações. O repositório e os hashes não constituem registro concedido pelo INPI, comprovação de novidade ou definição de titularidade. O pedido de registro de programa de computador é uma etapa própria.

## Redes corrigidas

As 299 ações do acervo público estão representadas; 290 tiveram a ficha nominal conferida nesta rodada e 9 permanecem como histórico não reobservado. O grafo permite alternar cadastro PPGCA e equipe completa. Pesquisa reúne listagens atuais e equipes documentais com data de emissão própria. Há códigos distintos com títulos iguais, sinalizados para conferência institucional. O grafo é pessoa → projeto, sem pressupor colaboração direta entre todos os pares. Cadastros e vigências são filtros distintos. Consulte CHANGELOG.md e os arquivos auditoria-redes.json e arestas-projetos.csv.


## Consulta pública de 01/12/2026

Método v1.1 preservado. 292 equipes de extensão conferidas, incluindo 6 ações antes ausentes da base. 98 códigos de pesquisa reconsultados em listagens; 16 equipes documentais mantidas com suas datas originais. Cobertura pública parcial. Artigos e matrículas não foram atualizados. Ver revisao-redes-2026-12-01.json e auditoria-redes.json.

## Consulta pública e auditoria bibliográfica de 01/01/2027

Foram conferidas 290 fichas nominais de extensão e reconsultados 98 códigos de pesquisa. Seis ações foram incorporadas e nove ações históricas não reobservadas foram mantidas como histórico. A auditoria bibliográfica cobriu 34 perfis, 313 registros catalogados, Crossref, páginas públicas de produção do SIGAA e evidências OpenAlex anteriores. Falhas de fonte permanecem pendências e não equivalem a produção zero. Consulte `revisao-bibliografica-2027-01-01.json` e `auditoria-bibliografica-2027-01-01.json`.

## Varredura de 03/12/2026

A aba Atualização apresenta a cobertura por fonte, os DOI pendentes e as
incorporações documentadas. Veja [a revisão bibliográfica e de redes](revisao-bibliografica-2026-12-03.json).
As páginas públicas do SIGAA, OpenAlex, Crossref e editoras foram consultadas
com escopo desde janeiro de 2025. Ausência de resposta ou de perfil público
fica na cobertura como lacuna. Atribuição ao programa requer evidência
independente da mera semelhança de nomes.

Para gerar a edição portátil e as exportações com os registros validados,
execute `python3 scripts/preparar_redes_publicas.py` em uma cópia da raiz
do repositório. O GitHub Pages executa essa etapa na publicação.

## Endereço para consulta

[Observatório Científico PPGCA](https://ernandes-sobreira.github.io/observatorio-PPGCA/)

O endereço acima é a referência para divulgação do painel. Os DOI candidatos seguem na [fila de triagem](docs/triagem-dois-2026-12-03.md) para revisão futura, sem impacto nos indicadores já publicados.
