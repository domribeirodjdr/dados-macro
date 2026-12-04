# APP_DADOS_MACRO — dados macroeconómicos de Portugal

Ficheiro `macro.json` com os indicadores macroeconómicos (PIB, inflação, desemprego e previsões) usados no **Relatório de Gestão** da app Análise QES + SAF-T (`03_APPS/APP_ANALISE_QES`, desde a v2.3).

- Publicado em https://domribeirodjdr.github.io/dados-macro/macro.json (repositório público `domribeirodjdr/dados-macro`, GitHub Pages).
- A app tenta ler este ficheiro quando abre. Se não houver internet, usa os dados que traz embutidos (os desta pasta na altura em que a versão foi montada).
- Só contém dados públicos. Nada das empresas é enviado: a app só faz o download deste ficheiro.

## Atualizar (1 ou 2 vezes por ano)

1. Editar `macro.json`:
   - `anos.AAAA`: `pib` (crescimento real, %), `ipc` (variação média anual, %), `desemprego` (%), `fonte` e, opcionalmente, `notas` (frase que entra no texto do enquadramento).
   - `previsoes.AAAA`: `pib`, `ipc` e `fonte` (ex.: Boletim Económico do Banco de Portugal).
   - Mudar `atualizado` para a data do dia (`AAAA-MM-DD`): a app só aceita dados online mais recentes do que os que já tem.
2. `git commit` + `git push`: o GitHub Pages publica sozinho em 1 ou 2 minutos.

Quando sai o INE (contas nacionais anuais em fevereiro/março) e quando sai cada Boletim Económico do Banco de Portugal (março, junho, outubro, dezembro).

## Fontes da versão de 2026-12-04
- PIB 2016–2025: INE, contas nacionais anuais (quadro do GEE de 27-03-2026); 2025 = 1,9% (INE, 27-02-2026).
- Desemprego 2025 = 6,0%, 2024 = 6,4% (INE).
- IPC 2025 = 2,3%, 2024 = 2,4%, 2023 = 4,3% (INE; o de 2025 convém confirmar no destaque anual do IPC).
- Previsões 2026/2027: Banco de Portugal, Boletim Económico de outubro de 2026 (PIB 2,3% e 1,8%; inflação 3,1% e 2,4%).
