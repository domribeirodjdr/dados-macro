# APP_DADOS_MACRO — dados macroeconómicos de Portugal

Ficheiro `macro.json` com os indicadores macroeconómicos (PIB, inflação, desemprego e previsões) usados no **Relatório de Gestão** da app Análise QES + SAF-T (`03_APPS/APP_ANALISE_QES`, desde a v2.3).

- Publicado em https://domribeirodjdr.github.io/dados-macro/macro.json (repositório público `domribeirodjdr/dados-macro`, GitHub Pages).
- A app tenta ler este ficheiro quando abre. Se não houver internet, usa os dados que traz embutidos (os desta pasta na altura em que a versão foi montada).
- Só contém dados públicos. Nada das empresas é enviado: a app só faz o download deste ficheiro.

## Atualização automática (como na app WACC)

Todas as segundas-feiras às 06:30 UTC, a tarefa `.github/workflows/atualizar-macro.yml` corre `scripts/atualizar_macro.py`, que vai buscar à API do INE:

| Dado | Indicador INE | Como |
|---|---|---|
| PIB (crescimento real) | 0013430, PIB em volume encadeado, trimestral (Base 2021) | soma dos 4 trimestres do ano face ao ano anterior |
| Inflação (IPC) | 0014649, taxa de variação média dos últimos 12 meses (Base 2025) | valor de dezembro, Portugal, Total |
| Desemprego | 0012173, taxa de desemprego anual (Série 2021) | Portugal, HM |

Se algum valor mudar (dados novos ou revistos), grava o `macro.json` e muda a data `atualizado`. O GitHub Pages republica e as apps passam a usar os dados novos na abertura seguinte. Também se pode correr à mão: separador **Actions** do repositório → "Atualizar dados macro (INE)" → **Run workflow**, ou `python scripts/atualizar_macro.py` nesta pasta, seguido de push.

## As previsões do Banco de Portugal

As previsões (`previsoes.AAAA`: `pib`, `ipc`, `fonte`) saem nos Boletins Económicos do Banco de Portugal (março, junho, outubro e dezembro). O Banco de Portugal não tem API para elas (o BPstat só tem dados observados), mas o Conselho das Finanças Públicas publica o [histórico de projeções](https://www.cfp.pt/en/data/projection-history) de todas as instituições num CSV. Desde 04-12-2026 a mesma tarefa semanal lê daí o boletim mais recente do Banco de Portugal (PIB real, IHPC e taxa de desemprego) e grava as previsões para o ano corrente e seguintes. O campo `previsoes_boletim` (AAAA-MM) diz de que boletim são. Nunca substitui previsões de um boletim mais recente já gravado (por exemplo, introduzidas à mão).

O CFP só atualiza o CSV alguns dias depois de cada boletim. Se for preciso antes disso, ou se o CFP mudar a página, introduz-se à mão:

**No PC (não vai para o GitHub, ver `.gitignore`):**
- `dados_macro.py`, no Repositório de Scripts, grupo **Diversos**: "Atualizar dados macro (INE + previsões do Banco de Portugal)". Faz `git pull`, atualiza os dados do INE e, se indicar o mês do boletim e as projeções do PIB e da inflação (ano do boletim e seguinte), grava-as. Depois faz commit e push.
- Lembrete: a tarefa agendada `\DDR\Lembrete previsoes BdP (dia 25)` corre `agendado_lembrete_previsoes.bat` no dia 25 de cada mês (`dados_macro.py --lembrete`). Se já saiu um boletim mais recente do que `previsoes_boletim`, envia um email (sinal de que o CFP ainda não tem o boletim novo, ou de que a leitura automática deixou de funcionar). Também está no repositório, em Tarefas Agendadas. Registos em `logs\`.

Também se pode editar o `macro.json` diretamente (mudando `atualizado` e `previsoes_boletim`) e fazer push. Se ficarem desatualizadas, a app continua a usar as últimas; se não houver previsão para o ano seguinte, o Relatório de Gestão marca-a a amarelo para completar. As `notas` de cada ano (frase extra no enquadramento) também são manuais e o script mantém-nas.

## Notas sobre os dados (2026-12-04)
- PIB: a série do INE foi revista; com os dados de novembro de 2026, 2024 = 2,7% (e não 2,2%) e 2025 = 1,9%.
- Desemprego 2025 = 6,0%, 2024 = 6,4% (INE).
- IPC 2025 = 2,3%, 2024 = 2,4%, 2023 = 4,3% (INE; o de 2025 convém confirmar no destaque anual do IPC).
- Previsões 2026/2027: Banco de Portugal, Boletim Económico de outubro de 2026 (PIB 2,3% e 1,8%; inflação 3,1% e 2,4%).
