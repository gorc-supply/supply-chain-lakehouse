"""Exporta o mart_forecast_input para Parquet numa pasta local FORA do repositório, para o Forecast Lab.

Usa o conector SQL oficial do Databricks para Python (databricks-sql-connector), autenticado com o login OAuth U2M
da Databricks CLI (via databricks-sdk) e baixa em Arrow, uma loja por vez (partição loja_id=...), para não estourar memória nem a cota.

Uso:
  python tools/exportar_forecast_input.py                         todas as lojas do recorte
  python tools/exportar_forecast_input.py --lojas CA_1 --categorias FOODS --desde 2015-01-01
  python tools/exportar_forecast_input.py --destino D:/dados/forecast-lab

Host e HTTP path vêm do perfil da Databricks CLI (tools/ambiente.py), só em memória; ou de DATABRICKS_HOST e
DATABRICKS_HTTP_PATH. Destino padrão: %USERPROFILE%/dados/forecast-lab/mart_forecast_input/.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

import pyarrow as pa

try:  # o Smart App Control do Windows pode bloquear a DLL de Parquet do pyarrow (ver docs/sql-explicado/mart_forecast_input.md)
    import pyarrow.parquet as pq
except ImportError as erro:  # noqa: F841
    pq = None
from databricks import sql

sys.path.insert(0, str(Path(__file__).parent))
import ambiente  # noqa: E402

TABELA = "workspace.m5_marts.mart_forecast_input"


def lista_sql(valores: list[str]) -> str:
    return ", ".join("'" + v.replace("'", "") + "'" for v in valores)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lojas", nargs="*", help="lojas (padrão: todas do recorte)")
    ap.add_argument("--categorias", nargs="*", help="FOODS, HOBBIES, HOUSEHOLD")
    ap.add_argument("--desde", help="data mínima (AAAA-MM-DD)")
    ap.add_argument("--incluir-pre-lancamento", action="store_true")
    ap.add_argument("--destino", default=str(Path.home() / "dados" / "forecast-lab" / "mart_forecast_input"))
    a = ap.parse_args()

    destino = Path(a.destino)
    raiz = Path(__file__).resolve().parents[1]
    if raiz in destino.resolve().parents:
        sys.exit("o destino não pode ficar dentro do repositório")
    destino.mkdir(parents=True, exist_ok=True)

    ambiente.preparar()
    # Reaproveita o login OAuth da Databricks CLI (perfil supply-chain-lakehouse) pelo databricks-sdk; com
    # DATABRICKS_TOKEN definido (CI), usa o token.
    if os.environ.get("DATABRICKS_TOKEN"):
        credenciais = {"access_token": os.environ["DATABRICKS_TOKEN"]}
    else:
        from databricks.sdk.core import Config
        cfg = Config(profile=os.environ.get("DATABRICKS_CONFIG_PROFILE", "supply-chain-lakehouse"))
        credenciais = {"credentials_provider": lambda: cfg.authenticate}
    with sql.connect(server_hostname=os.environ["DATABRICKS_HOST"], http_path=os.environ["DATABRICKS_HTTP_PATH"],
                     **credenciais) as con, con.cursor() as cur:
        lojas = a.lojas
        if not lojas:
            cur.execute(f"SELECT DISTINCT loja_id FROM {TABELA} ORDER BY loja_id")
            lojas = [r[0] for r in cur.fetchall()]
        total = 0
        for loja in lojas:
            filtros = [f"loja_id = '{loja}'"]
            if a.categorias:
                filtros.append(f"categoria_id IN ({lista_sql(a.categorias)})")
            if a.desde:
                filtros.append(f"data >= DATE'{a.desde}'")
            if not a.incluir_pre_lancamento:
                filtros.append("NOT antes_lancamento")
            inicio = time.time()
            cur.execute(f"SELECT * FROM {TABELA} WHERE {' AND '.join(filtros)} ORDER BY serie_id, data")
            tabela = cur.fetchall_arrow()
            pasta = destino / f"loja_id={loja}"
            pasta.mkdir(parents=True, exist_ok=True)
            if pq is not None:
                pq.write_table(tabela.drop(["loja_id"]), pasta / "parte-0.parquet", compression="zstd")
            else:
                with pa.OSFile(str(pasta / "parte-0.arrow"), "wb") as f, pa.ipc.new_file(f, tabela.schema) as wr:
                    wr.write_table(tabela)
                print("  aviso: pyarrow sem suporte a Parquet neste PC; gravei Arrow IPC (.arrow)")
            total += tabela.num_rows
            print(f"{loja}: {tabela.num_rows:,} linhas em {time.time() - inicio:.0f}s")
    print(f"total: {total:,} linhas em {destino}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
