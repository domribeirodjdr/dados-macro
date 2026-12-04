"""
Atualiza o macro.json (dados macroeconómicos de Portugal) a partir da API do INE.

Fontes (API JSON do INE, https://www.ine.pt/ine/json_indicador/pindica.jsp):
  - PIB: 0013430 - Produto interno bruto, dados encadeados em volume (Base 2021), trimestral.
         Crescimento real anual = soma dos 4 trimestres do ano / soma dos 4 do ano anterior - 1.
  - IPC: 0014649 - Índice de preços no consumidor, taxa de variação média dos últimos 12 meses
         (Base 2025); o valor de dezembro é a variação média anual. Portugal, Total.
  - Desemprego: 0012173 - Taxa de desemprego (Série 2021), anual. Portugal, HM.

Previsões ("previsoes"): o Banco de Portugal não tem API para as projeções (o BPstat só tem dados
observados), mas o Conselho das Finanças Públicas (CFP) publica o histórico de projeções de todas as
instituições num CSV (https://www.cfp.pt/en/data/projection-history). Daí sai o Boletim Económico mais
recente do Banco de Portugal (PIB real, IHPC e taxa de desemprego). O link do CSV muda a cada atualização ("_data[N].csv"),
por isso lê-se primeiro da página. Só se gravam se o boletim for igual ou mais recente do que o que já
está no ficheiro ("previsoes_boletim"); assim uma introdução manual mais recente não é desfeita.
As "notas" de cada ano mantêm-se.

Se um valor não vier (INE em baixo, ano ainda sem dados), fica o que já estava no ficheiro.
Só muda a data "atualizado" quando algum valor muda.

Corre localmente (python scripts/atualizar_macro.py) ou pelo GitHub Actions. Sem dependências.
"""

import csv
import datetime as dt
import io
import json
import re
from decimal import ROUND_HALF_UP, Decimal
import sys
import time
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "macro.json"
URL = "https://www.ine.pt/ine/json_indicador/pindica.jsp?op=2&varcd={cod}&Dim1={per}{extra}&lang=PT"
PRIMEIRO_ANO = 2019
FONTE = "INE (contas nacionais trimestrais; IPC; Inquérito ao Emprego) - atualização automática"


def ine(cod, per, extra=""):
    """Devolve a lista de registos do INE para um indicador e período (vazia se não houver)."""
    url = URL.format(cod=cod, per=per, extra=extra)
    for tentativa in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "dados-macro/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                j = json.load(r)
            j = j[0] if isinstance(j, list) else j
            return [x for v in (j.get("Dados") or {}).values() for x in v]
        except Exception as e:  # noqa: BLE001
            if tentativa == 2:
                print(f"  aviso: falhou {cod} {per}: {e}")
            time.sleep(2 * (tentativa + 1))
    return []


def num(x):
    try:
        return float(x["valor"])
    except (KeyError, TypeError, ValueError):
        return None


def pib_volume(ano):
    """Soma dos 4 trimestres (milhões de euros, volume encadeado). None se faltar algum."""
    soma = 0.0
    for q in range(1, 5):
        regs = [num(x) for x in ine("0013430", f"S5A{ano}{q}", "&Dim2=PT")]
        regs = [v for v in regs if v is not None]
        if not regs:
            return None
        soma += regs[0]
    return soma


def ipc_medio(ano):
    regs = ine("0014649", f"S3A{ano}12", "&Dim2=PT&Dim3=T")
    vals = [num(x) for x in regs if x.get("geocod") == "PT" and x.get("dim_3") == "T"]
    return vals[0] if vals and vals[0] is not None else None


def desemprego(ano):
    regs = ine("0012173", f"S7A{ano}", "&Dim2=PT")
    vals = [num(x) for x in regs if x.get("geocod") == "PT" and x.get("dim_3") == "T"]
    return vals[0] if vals and vals[0] is not None else None


PAGINA_CFP = "https://www.cfp.pt/en/data/projection-history"
MESES_PT = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro",
            "outubro", "novembro", "dezembro"]
VARIAVEIS_BDP = {"Real GDP": "pib", "HICP": "ipc", "Unemployment rate": "desemprego"}


def baixar(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (dados-macro)"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read()


def previsoes_bdp():
    """Último Boletim Económico do Banco de Portugal no histórico do CFP: ("AAAA-MM", fonte, {ano: {pib, ipc, desemprego}})."""
    pagina = baixar(PAGINA_CFP).decode("utf-8", errors="replace")
    m = re.search(r'href="([^"]*_data[^"]*\.csv)"', pagina)
    if not m:
        raise RuntimeError("não encontrei o CSV na página do CFP")
    url = m.group(1).replace("[", "%5B").replace("]", "%5D")
    linhas = list(csv.DictReader(io.StringIO(baixar(url).decode("utf-8-sig", errors="replace")), delimiter=";"))
    bdp = [r for r in linhas if r.get("Institution") == "BdP" and r.get("Variable") in VARIAVEIS_BDP
           and "Bulletin" in (r.get("Publication") or "")]
    if not bdp:
        raise RuntimeError("o CSV do CFP não tem projeções do Banco de Portugal")
    data = max(r["Date"] for r in bdp)
    ult = [r for r in bdp if r["Date"] == data]
    boletim = data[:7]
    fonte = f"Banco de Portugal, Boletim Económico de {MESES_PT[int(data[5:7]) - 1]} de {data[:4]}"
    prev = {}
    for r in ult:
        try:
            v = float(Decimal(r["Value"].replace(",", ".")).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)) + 0.0
        except Exception:  # noqa: BLE001
            continue
        prev.setdefault(r["Year"], {})[VARIAVEIS_BDP[r["Variable"]]] = v
    return boletim, fonte, prev


def main():
    dados = json.loads(DESTINO.read_text(encoding="utf-8"))
    anos = dados.setdefault("anos", {})
    hoje = dt.date.today()
    ultimo = hoje.year - 1 if hoje.month >= 2 else hoje.year - 2

    volumes = {a: pib_volume(a) for a in range(PRIMEIRO_ANO - 1, ultimo + 1)}
    mudou, obtidos = [], 0
    for a in range(PRIMEIRO_ANO, ultimo + 1):
        novo = {}
        if volumes.get(a) and volumes.get(a - 1):
            novo["pib"] = round((volumes[a] / volumes[a - 1] - 1) * 100, 1) + 0.0
        v = ipc_medio(a)
        if v is not None:
            novo["ipc"] = round(v, 1) + 0.0
        v = desemprego(a)
        if v is not None:
            novo["desemprego"] = round(v, 1) + 0.0
        obtidos += len(novo)
        reg = anos.setdefault(str(a), {})
        for k, v in novo.items():
            if reg.get(k) != v:
                mudou.append(f"{a} {k}: {reg.get(k)} -> {v}")
                reg[k] = v
        if novo:
            reg["fonte"] = FONTE
        print(a, novo)

    if obtidos == 0:
        print("Aviso: o INE não devolveu nenhum valor; ficam os dados anteriores.")
    dados["anos"] = {k: anos[k] for k in sorted(anos)}

    # previsões do Banco de Portugal (via CFP)
    ok_prev = False
    try:
        boletim, fonte, prev = previsoes_bdp()
        ok_prev = True
        tem = dados.get("previsoes_boletim")
        print(f"Previsões no CFP: {fonte} ({boletim}); no ficheiro: {tem}")
        if tem and boletim < tem:
            print("  O ficheiro já tem previsões de um boletim mais recente: ficam as do ficheiro.")
        else:
            P = dados.setdefault("previsoes", {})
            for ano, v in sorted(prev.items()):
                if int(ano) < hoje.year:
                    continue  # anos já fechados: valem os dados do INE
                novo = dict(v, fonte=fonte)
                if {k: P.get(ano, {}).get(k) for k in novo} != novo:
                    mudou.append(f"previsões {ano}: {P.get(ano)} -> {novo}")
                    P[ano] = dict(P.get(ano, {}), **novo)
            if tem != boletim:
                mudou.append(f"previsoes_boletim: {tem} -> {boletim}")
                dados["previsoes_boletim"] = boletim
            dados["previsoes"] = {k: P[k] for k in sorted(P)}
    except Exception as e:  # noqa: BLE001
        print(f"Aviso: não foi possível ler as previsões do CFP ({e}); ficam as anteriores.")

    if obtidos == 0 and not ok_prev:
        print("ERRO: nem o INE nem o CFP responderam; o macro.json fica igual.")
        return 1
    if mudou:
        dados["atualizado"] = hoje.isoformat()
        DESTINO.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("Alterações:\n  " + "\n  ".join(mudou))
    else:
        print("Sem alterações.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
