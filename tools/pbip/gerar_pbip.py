"""Gera o projeto Power BI (PBIP) por código: modelo semântico em TMDL e relatório em PBIR.

- Tipos das colunas lidos do information_schema do Databricks (nada digitado à mão).
- Host e HTTP path NUNCA entram aqui: os parâmetros do Power Query nascem com placeholders; o
  tools/pbip-sanitize.ps1 põe os valores reais só na sua máquina e tira antes do commit.
- Medidas DAX com descrição dentro do modelo; powerbi/MEDIDAS.md é gerado da mesma lista.

Uso: python tools/pbip/gerar_pbip.py   (precisa do login da Databricks CLI para ler o information_schema)
"""
from __future__ import annotations

import json
import shutil
import sys
import uuid
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "tools"))
import sql as sqltool  # noqa: E402

NOME = "SupplyChainLakehouse"
PBI = RAIZ / "powerbi"
SM = PBI / f"{NOME}.SemanticModel"
RP = PBI / f"{NOME}.Report"
PLACEHOLDER_HOST = "dbc-xxxxxxxx-xxxx.cloud.databricks.com"
PLACEHOLDER_PATH = "/sql/1.0/warehouses/0000000000000000"
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric"
# conector padrão do parâmetro Conector (ADR-005); pode trocar com a variável PBI_CONECTOR
import os
CONECTOR = os.environ.get("PBI_CONECTOR", "Databricks")

# ----------------------------------------------------------------------------------------------- tabelas
# nome no modelo -> (mart no Databricks, descrição, colunas ocultas, transformação M opcional)
TABELAS = {
    "Lojas": ("dim_loja", "Lojas do recorte (10 lojas em 3 estados).", [], None),
    "Estados": ("dim_loja", "Estados do recorte, derivados de dim_loja.", [],
                'Table.Distinct(Table.SelectColumns(Tabela, {"estado_id", "estado_nome"}))'),
    "Categorias": ("dim_item", "Categorias de produto, derivadas de dim_item.", [],
                   'Table.Distinct(Table.SelectColumns(Tabela, {"categoria_id"}))'),
    "Demanda semanal": ("mart_demanda_semanal_categoria", "Demanda semanal por loja e categoria (mart_demanda_semanal_categoria).", [], None),
    "ABC XYZ": ("mart_abc_xyz", "Classificação ABC (valor) e XYZ (variabilidade) por série, últimas 52 semanas (mart_abc_xyz).", [], None),
    "Matriz ABC XYZ": ("mart_abc_xyz_matriz", "Matriz ABC × XYZ por loja, já pivotada no SQL (mart_abc_xyz_matriz).", [], None),
    "Intermitência": ("mart_intermitencia", "Classificação de Syntetos-Boylan por série (mart_intermitencia).", [], None),
    "Dia da semana": ("mart_sazonalidade_dia_semana", "Índice de dia da semana por estado e categoria.", [], None),
    "Eventos": ("mart_uplift_eventos", "Uplift de cada dia com evento contra a linha de base (mart_uplift_eventos).", [], None),
    "SNAP": ("mart_efeito_snap", "Efeito do SNAP por estado e categoria (mart_efeito_snap).", [], None),
    "Preço e volume": ("mart_preco_volume", "Mudanças de preço de 5% ou mais e o volume antes e depois (mart_preco_volume).", [], None),
}

# colunas que ordenam outras
ORDENAR_POR = {("Dia da semana", "dia_semana_nome"): "ordem_dia_semana"}

RELACOES = [
    ("Demanda semanal", "loja_id", "Lojas", "loja_id"),
    ("Demanda semanal", "categoria_id", "Categorias", "categoria_id"),
    ("ABC XYZ", "loja_id", "Lojas", "loja_id"),
    ("ABC XYZ", "categoria_id", "Categorias", "categoria_id"),
    ("Matriz ABC XYZ", "loja_id", "Lojas", "loja_id"),
    ("Intermitência", "loja_id", "Lojas", "loja_id"),
    ("Intermitência", "categoria_id", "Categorias", "categoria_id"),
    ("Dia da semana", "estado_id", "Estados", "estado_id"),
    ("Dia da semana", "categoria_id", "Categorias", "categoria_id"),
    ("Eventos", "estado_id", "Estados", "estado_id"),
    ("Eventos", "categoria_id", "Categorias", "categoria_id"),
    ("SNAP", "estado_id", "Estados", "estado_id"),
    ("SNAP", "categoria_id", "Categorias", "categoria_id"),
    ("Preço e volume", "loja_id", "Lojas", "loja_id"),
    ("Preço e volume", "categoria_id", "Categorias", "categoria_id"),
    ("Lojas", "estado_id", "Estados", "estado_id"),
]

# ----------------------------------------------------------------------------------------------- medidas
# (tabela, nome, DAX, formato, pasta, descrição, por que esse padrão)
MEDIDAS = [
    ("Demanda semanal", "Unidades vendidas", "SUM ( 'Demanda semanal'[unidades] )", "#,0", "Demanda",
     "Unidades vendidas no contexto do filtro.", "Soma simples sobre o mart agregado; a agregação pesada já foi feita no dbt."),
    ("Demanda semanal", "Receita total", "SUM ( 'Demanda semanal'[receita] )", "\\$#,0", "Demanda",
     "Receita (unidades × preço da semana), em dólares.", "Idem."),
    ("Demanda semanal", "Unidades (média móvel 4s)", "SUM ( 'Demanda semanal'[media_movel_4s] )", "#,0", "Demanda",
     "Soma das médias móveis de 4 semanas de cada loja e categoria (média móvel calculada no SQL).",
     "A média móvel é aditiva entre lojas e categorias (média de somas = soma de médias com a mesma janela), então somar no DAX é correto e evita refazer a window aqui."),
    ("Demanda semanal", "Variação contra o ano anterior",
     "VAR base = SUM ( 'Demanda semanal'[unidades_ano_anterior] )\n"
     "VAR atual = SUMX ( FILTER ( 'Demanda semanal', NOT ISBLANK ( 'Demanda semanal'[unidades_ano_anterior] ) ), 'Demanda semanal'[unidades] )\n"
     "RETURN DIVIDE ( atual - base, base )",
     "+0.0%;-0.0%;0.0%", "Demanda",
     "Unidades contra as mesmas semanas 52 semanas antes, só nas semanas que têm ano anterior.",
     "Compara só as semanas com base (FILTER + NOT ISBLANK); sem isso o primeiro ano entraria no numerador sem base e inflaria a variação. DIVIDE evita divisão por zero."),
    ("Demanda semanal", "Lojas ativas", "DISTINCTCOUNT ( 'Demanda semanal'[loja_id] )", "0", "Demanda",
     "Lojas com venda no contexto.", "DISTINCTCOUNT na tabela de fato respeita os filtros de categoria e estado."),
    ("ABC XYZ", "Séries", "COUNTROWS ( 'ABC XYZ' )", "#,0", "Classificação",
     "Quantidade de séries (item × loja).", "COUNTROWS conta linhas do grão série; não depende de coluna."),
    ("ABC XYZ", "Valor 52 semanas", "SUM ( 'ABC XYZ'[valor_janela] )", "\\$#,0", "Classificação",
     "Receita das últimas 52 semanas completas.", "Soma simples."),
    ("ABC XYZ", "% do valor",
     "DIVIDE ( [Valor 52 semanas], CALCULATE ( [Valor 52 semanas], REMOVEFILTERS ( 'ABC XYZ'[classe_abc], 'ABC XYZ'[classe_xyz], 'ABC XYZ'[classe_abc_xyz] ) ) )",
     "0.0%", "Classificação",
     "Fatia do valor que a célula ABC/XYZ representa, mantendo os filtros de loja e categoria.",
     "REMOVEFILTERS só nas colunas de classe: o denominador continua respeitando loja, estado e categoria. ALL na tabela inteira quebraria esses filtros."),
    ("ABC XYZ", "% das séries",
     "DIVIDE ( [Séries], CALCULATE ( [Séries], REMOVEFILTERS ( 'ABC XYZ'[classe_abc], 'ABC XYZ'[classe_xyz], 'ABC XYZ'[classe_abc_xyz] ) ) )",
     "0.0%", "Classificação", "Fatia das séries que a célula representa.", "Mesmo padrão do % do valor."),
    ("Intermitência", "Séries no grão diário",
     "VAR classe = SELECTEDVALUE ( 'Classes de demanda'[classe] )\n"
     "RETURN CALCULATE ( COUNTROWS ( 'Intermitência' ), 'Intermitência'[classe_sb_diaria] = classe )",
     "#,0", "Intermitência",
     "Séries em cada classe de Syntetos-Boylan calculada no grão diário.",
     "A tabela 'Classes de demanda' é desconectada: o eixo do gráfico vem dela e cada medida filtra uma coluna diferente (diária ou semanal). Assim as duas classificações ficam lado a lado no mesmo eixo, coisa que um relacionamento só não permite."),
    ("Intermitência", "Séries no grão semanal",
     "VAR classe = SELECTEDVALUE ( 'Classes de demanda'[classe] )\n"
     "RETURN CALCULATE ( COUNTROWS ( 'Intermitência' ), 'Intermitência'[classe_sb_semanal] = classe )",
     "#,0", "Intermitência", "Séries em cada classe de Syntetos-Boylan no grão semanal.", "Mesmo padrão da anterior."),
    ("Intermitência", "% no grão diário", "DIVIDE ( [Séries no grão diário], COUNTROWS ( 'Intermitência' ) )", "0.0%", "Intermitência",
     "Fatia das séries em cada classe, grão diário.", "COUNTROWS sem o filtro da classe vira o total do contexto (loja, categoria)."),
    ("Intermitência", "% no grão semanal", "DIVIDE ( [Séries no grão semanal], COUNTROWS ( 'Intermitência' ) )", "0.0%", "Intermitência",
     "Fatia das séries em cada classe, grão semanal.", "Idem."),
    ("Intermitência", "ADI médio", "AVERAGE ( 'Intermitência'[adi_diario] )", "0.00", "Intermitência",
     "Intervalo médio entre vendas, em dias.", "Média simples por série."),
    ("Intermitência", "CV² médio", "AVERAGE ( 'Intermitência'[cv2_diario] )", "0.00", "Intermitência",
     "CV² médio dos tamanhos de venda não nulos.", "Média simples por série."),
    ("Dia da semana", "Índice do dia da semana", "AVERAGE ( 'Dia da semana'[indice_dia_semana] )", "0.00", "Sazonalidade",
     "Média do índice de dia da semana (1,00 = dia médio).",
     "AVERAGE porque o índice é razão: somar índices de estados diferentes não tem sentido; a média dá o índice típico."),
    ("Eventos", "Uplift médio", "AVERAGE ( 'Eventos'[uplift_pct] )", "+0.0%;-0.0%;0.0%", "Eventos",
     "Uplift médio dos dias com evento contra o mesmo dia da semana nas 4 semanas anteriores sem evento.",
     "Média das ocorrências (cada ano, estado e categoria pesa igual), não a razão das somas, para um estado grande não dominar."),
    ("Eventos", "Uplift (8 maiores e 8 menores)",
     "VAR posicao = RANKX ( ALLSELECTED ( 'Eventos'[evento_nome] ), [Uplift médio], , DESC )\n"
     "VAR total = COUNTROWS ( ALLSELECTED ( 'Eventos'[evento_nome] ) )\n"
     "RETURN IF ( posicao <= 8 || posicao > total - 8, [Uplift médio] )",
     "+0.0%;-0.0%;0.0%", "Eventos",
     "Uplift médio só dos 8 eventos que mais aumentam e dos 8 que mais derrubam a venda; os do meio ficam em branco.",
     "RANKX sobre ALLSELECTED ranqueia os eventos visíveis no filtro atual; devolver BLANK para o meio faz o gráfico omitir essas barras, sem filtro Top N fixo no visual. Com 30 eventos, o gráfico inteiro não cabia sem rolagem."),
    ("Eventos", "Ocorrências", "COUNTROWS ( 'Eventos' )", "#,0", "Eventos", "Dias com evento × estado × categoria.", "COUNTROWS."),
    ("SNAP", "Efeito SNAP", "AVERAGE ( 'SNAP'[efeito_snap_pct] )", "+0.0%;-0.0%;0.0%", "SNAP",
     "Diferença média de vendas nos dias com SNAP contra dias sem SNAP, no mesmo dia da semana.", "AVERAGE de uma razão já calculada no SQL."),
    ("Preço e volume", "Mudanças de preço", "COUNTROWS ( 'Preço e volume' )", "#,0", "Preço",
     "Semanas em que o preço mudou 5% ou mais.", "COUNTROWS."),
    ("Preço e volume", "Elasticidade mediana", "MEDIAN ( 'Preço e volume'[elasticidade_arco] )", "0.00", "Preço",
     "Mediana da elasticidade de arco aproximada. Correlação, não causa.",
     "MEDIAN e não AVERAGE: a elasticidade explode quando o volume de base é pequeno e a média vira refém dos extremos."),
    ("Preço e volume", "Variação de volume mediana", "MEDIAN ( 'Preço e volume'[variacao_volume_pct] )", "+0.0%;-0.0%;0.0%", "Preço",
     "Mediana da variação do volume semanal (4 semanas depois contra 4 antes).", "MEDIAN pelo mesmo motivo."),
]


def tipo_pbi(tipo_sql: str) -> tuple[str, str | None]:
    t = tipo_sql.upper()
    if t.startswith(("STRING", "VARCHAR", "CHAR")):
        return "string", None
    if t in ("INT", "BIGINT", "SMALLINT", "TINYINT", "LONG", "INTEGER"):
        return "int64", "0"
    if t.startswith("DECIMAL"):
        escala = int(t.split(",")[1].rstrip(")")) if "," in t else 0
        # decimal com escala 2 (dinheiro, médias) vira "decimal" (fixo, 4 casas); razões com mais casas viram double
        return ("decimal", "#,0.00") if escala <= 2 else ("double", "0.0000")
    if t in ("DOUBLE", "FLOAT"):
        return "double", "0.0000"
    if t == "BOOLEAN":
        return "boolean", None
    if t == "DATE":
        return "dateTime", "Short Date"
    if t.startswith("TIMESTAMP"):
        return "dateTime", "General Date"
    return "string", None


def colunas_do_databricks() -> dict[str, list[tuple[str, str]]]:
    w, wh = sqltool.cliente()
    marts = sorted({v[0] for v in TABELAS.values()})
    lista = ", ".join(f"'{m}'" for m in marts)
    cols, linhas = sqltool.executar(w, wh, f"""
        SELECT table_name, column_name, full_data_type, ordinal_position
        FROM workspace.information_schema.columns
        WHERE table_schema = 'm5_marts' AND table_name IN ({lista})
        ORDER BY table_name, ordinal_position""")
    saida: dict[str, list[tuple[str, str]]] = {}
    for t, c, tipo, _ in linhas:
        saida.setdefault(t, []).append((c, tipo))
    return saida


_TAGS = iter(range(1, 100000))


def tag() -> str:
    """lineageTag determinístico (mesma ordem de geração = mesmas tags), para o modelo não "mudar" a cada geração."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"supply-chain-lakehouse/{next(_TAGS)}"))


def tmdl_texto(s: str) -> str:
    import re
    return s if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", s) else "'" + s.replace("'", "''") + "'"


def escrever(p: Path, conteudo: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(conteudo, encoding="utf-8", newline="\n")


# ----------------------------------------------------------------------------------------------- modelo
def gerar_modelo(meta: dict[str, list[tuple[str, str]]]) -> None:
    escrever(SM / "definition.pbism", json.dumps({
        "$schema": f"{SCHEMA}/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.2", "settings": {}}, indent=2) + "\n")
    d = SM / "definition"
    escrever(d / "database.tmdl", "database\n\tcompatibilityLevel: 1600\n")
    refs = "".join(f"ref table {tmdl_texto(t)}\n" for t in list(TABELAS) + ["Classes de demanda"])
    escrever(d / "model.tmdl", (
        "model Model\n\tculture: pt-BR\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n"
        "\tdiscourageImplicitMeasures\n\tsourceQueryCulture: pt-BR\n\tdataAccessOptions\n"
        "\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n"
        "\tannotation PBI_QueryOrder = " + json.dumps(["DatabricksHost", "DatabricksHttpPath", "Conector", "FonteMarts"] + list(TABELAS), ensure_ascii=False) + "\n\n"
        + "queryGroup Parâmetros\n\n\tannotation PBI_QueryGroupOrder = 0\n\n"
        + refs + "\nref cultureInfo pt-BR\n"))
    # parâmetros do Power Query (com placeholders) e a fonte compartilhada
    escrever(d / "expressions.tmdl", f'''/// Host do workspace Databricks, sem https://. No repositório fica o placeholder; tools/pbip-sanitize.ps1 troca.
expression DatabricksHost = "{PLACEHOLDER_HOST}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]
	lineageTag: {tag()}
	queryGroup: Parâmetros

	annotation PBI_ResultType = Text

/// HTTP path do SQL warehouse. No repositório fica o placeholder.
expression DatabricksHttpPath = "{PLACEHOLDER_PATH}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]
	lineageTag: {tag()}
	queryGroup: Parâmetros

	annotation PBI_ResultType = Text

/// Qual conector usar: "Databricks" (OAuth; o que funcionou na Free Edition) ou "AzureDatabricks" (PAT; serve para AWS/GCP). Ver ADR-005.
expression Conector = "{CONECTOR}" meta [IsParameterQuery=true, List={{"AzureDatabricks", "Databricks"}}, DefaultValue="{CONECTOR}", Type="Text", IsParameterQueryRequired=true]
	lineageTag: {tag()}
	queryGroup: Parâmetros

	annotation PBI_ResultType = Text

/// Navegação até o schema m5_marts, com o driver ADBC (Implementation 2.0). Todas as tabelas partem daqui.
expression FonteMarts =
		let
		    Opcoes = [Catalog = null, Database = null, EnableAutomaticProxyDiscovery = null, Implementation = "2.0"],
		    Fonte =
		        if Conector = "Databricks"
		        then DatabricksMultiCloud.Catalogs(DatabricksHost, DatabricksHttpPath, Opcoes)
		        else Databricks.Catalogs(DatabricksHost, DatabricksHttpPath, Opcoes),
		    Catalogo = Fonte{{[Name = "workspace", Kind = "Database"]}}[Data],
		    Schema = Catalogo{{[Name = "m5_marts", Kind = "Schema"]}}[Data]
		in
		    Schema
	lineageTag: {tag()}
	queryGroup: Parâmetros

	annotation PBI_ResultType = Table

	annotation PBI_NavigationStepName = Navegação
''')
    medidas_por_tabela: dict[str, list] = {}
    for m in MEDIDAS:
        medidas_por_tabela.setdefault(m[0], []).append(m)
    for nome, (mart, desc, ocultas, transf) in TABELAS.items():
        cols = meta[mart]
        if transf:  # tabelas derivadas: só as colunas selecionadas
            manter = [c for c in cols if f'"{c[0]}"' in transf]
            cols = manter
        linhas = [f"/// {desc}", f"table {tmdl_texto(nome)}", f"\tlineageTag: {tag()}", ""]
        for (tabela, mnome, dax, fmt, pasta, mdesc, _) in medidas_por_tabela.get(nome, []):
            linhas.append(f"\t/// {mdesc}")
            if "\n" in dax:
                linhas.append(f"\tmeasure {tmdl_texto(mnome)} =")
                linhas += [f"\t\t\t{l}" for l in dax.split("\n")]
            else:
                linhas.append(f"\tmeasure {tmdl_texto(mnome)} = {dax}")
            linhas += [f"\t\tformatString: {fmt}", f"\t\tdisplayFolder: {pasta}", f"\t\tlineageTag: {tag()}", ""]
        for c, tipo in cols:
            dt, fmt = tipo_pbi(tipo)
            linhas += [f"\tcolumn {c}", f"\t\tdataType: {dt}"]
            if fmt:
                linhas.append(f"\t\tformatString: {fmt}")
            linhas.append("\t\tsummarizeBy: none")
            if (nome, c) in ORDENAR_POR:
                linhas.append(f"\t\tsortByColumn: {ORDENAR_POR[(nome, c)]}")
            if c in ocultas or c.startswith("_"):
                linhas.append("\t\tisHidden")
            linhas += [f"\t\tsourceColumn: {c}", f"\t\tlineageTag: {tag()}", "", "\t\tannotation SummarizationSetBy = Automatic", ""]
        passo = f"    Resultado = {transf}\n" if transf else ""
        ultimo = "Resultado" if transf else "Tabela"
        m_expr = (f"let\n    Tabela = FonteMarts{{[Name = \"{mart}\", Kind = \"Table\"]}}[Data]" + (",\n" if transf else "\n")
                  + (f"    Resultado = {transf}\n" if transf else "")
                  + f"in\n    {ultimo}")
        linhas += [f"\tpartition {tmdl_texto(nome)} = m", "\t\tmode: import", "\t\tsource ="]
        linhas += [f"\t\t\t\t{l}" for l in m_expr.split("\n")]
        linhas += ["", "\tannotation PBI_ResultType = Table", ""]
        escrever(d / "tables" / f"{nome}.tmdl", "\n".join(linhas))
    # tabela desconectada com as classes de Syntetos-Boylan (eixo comum aos grãos diário e semanal)
    escrever(d / "tables" / "Classes de demanda.tmdl", f"""/// Classes de Syntetos-Boylan, tabela desconectada para comparar os grãos diário e semanal no mesmo eixo.
table 'Classes de demanda'
	lineageTag: {tag()}

	column classe
		dataType: string
		summarizeBy: none
		sortByColumn: ordem
		sourceColumn: [classe]
		lineageTag: {tag()}

		annotation SummarizationSetBy = Automatic

	column ordem
		dataType: int64
		formatString: 0
		summarizeBy: none
		isHidden
		sourceColumn: [ordem]
		lineageTag: {tag()}

		annotation SummarizationSetBy = Automatic

	partition 'Classes de demanda' = calculated
		mode: import
		source = DATATABLE ( "classe", STRING, "ordem", INTEGER, {{ {{ "smooth", 1 }}, {{ "erratic", 2 }}, {{ "intermittent", 3 }}, {{ "lumpy", 4 }} }} )
""")
    rel = []
    for i, (t1, c1, t2, c2) in enumerate(RELACOES, 1):
        rel += [f"relationship rel_{i:02d}", f"\tfromColumn: {tmdl_texto(t1)}.{c1}", f"\ttoColumn: {tmdl_texto(t2)}.{c2}", ""]
    escrever(d / "relationships.tmdl", "\n".join(rel))
    escrever(d / "cultures" / "pt-BR.tmdl", "cultureInfo pt-BR\n")


# ----------------------------------------------------------------------------------------------- relatório
def campo(entidade: str, prop: str, medida: bool = False) -> dict:
    chave = "Measure" if medida else "Column"
    return {chave: {"Expression": {"SourceRef": {"Entity": entidade}}, "Property": prop}}


def proj(entidade: str, prop: str, medida: bool = False) -> dict:
    return {"field": campo(entidade, prop, medida), "queryRef": f"{entidade}.{prop}", "nativeQueryRef": prop}


def lit(v) -> dict:
    if isinstance(v, bool):
        return {"expr": {"Literal": {"Value": "true" if v else "false"}}}
    if isinstance(v, (int, float)):
        return {"expr": {"Literal": {"Value": f"{v}D"}}}
    return {"expr": {"Literal": {"Value": "'" + str(v).replace("'", "''") + "'"}}}


def cor(hex_: str) -> dict:
    return {"solid": {"color": lit(hex_)}}


def visual(nome, tipo, x, y, w, h, papeis: dict, titulo: str | None = None, z=0, ordem=None, objetos=None, extras=None):
    v = {"visualType": tipo, "query": {"queryState": {r: {"projections": p} for r, p in papeis.items()}}}
    if ordem:
        v["query"]["sortDefinition"] = {"sort": [{"field": ordem[0], "direction": ordem[1]}], "isDefaultSort": True}
    vco = {}
    if titulo:
        vco["title"] = [{"properties": {"show": lit(True), "text": lit(titulo), "fontSize": lit(11), "bold": lit(True)}}]
    vco["dropShadow"] = [{"properties": {"show": lit(False)}}]
    v["visualContainerObjects"] = vco
    if objetos:
        v["objects"] = objetos
    if extras:
        v.update(extras)
    return {"$schema": f"{SCHEMA}/item/report/definition/visualContainer/2.4.0/schema.json",
            "name": nome, "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z}, "visual": v}


def texto(nome, x, y, w, h, paragrafos: list[list[tuple[str, dict]]], z=0, fundo: str | None = None):
    pars = [{"textRuns": [{"value": t, "textStyle": estilo} for t, estilo in p]} for p in paragrafos]
    v = {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": pars}}]}}
    vco = {}
    if fundo:
        vco["background"] = [{"properties": {"show": lit(True), "color": cor(fundo), "transparency": lit(0)}}]
    v["visualContainerObjects"] = vco
    return {"$schema": f"{SCHEMA}/item/report/definition/visualContainer/2.4.0/schema.json",
            "name": nome, "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z}, "visual": v}


TITULO = {"fontSize": "18pt", "fontWeight": "bold", "color": "#1B2A41"}
SUB = {"fontSize": "10pt", "color": "#5B6B7F"}
AVISO = {"fontSize": "9pt", "color": "#7A4B00"}
CORPO = {"fontSize": "10pt", "color": "#1B2A41"}
NEGRITO = {"fontSize": "10pt", "fontWeight": "bold", "color": "#1B2A41"}
AVISO_TXT = ("M5 (Walmart, Kaggle) · 3 estados, 10 lojas, 30.490 séries · 29/01/2011 a 22/05/2016 · "
             "O M5 não tem estoque: venda zero pode ser falta de demanda ou ruptura (demanda censurada).")


def cabecalho(pagina: str, titulo: str, subtitulo: str) -> list[dict]:
    return [
        texto(f"{pagina}_titulo", 24, 12, 1232, 74, [[(titulo, TITULO)], [(subtitulo, SUB)]], z=1000),
        texto(f"{pagina}_aviso", 24, 684, 1232, 30, [[(AVISO_TXT, AVISO)]], z=1001, fundo="#FFF4E0"),
    ]


def card(nome, x, y, w, h, ent, medida, rotulo, z):
    return visual(nome, "card", x, y, w, h, {"Values": [proj(ent, medida, True)]}, None, z,
                  objetos={"categoryLabels": [{"properties": {"show": lit(False)}}],
                           "labels": [{"properties": {"fontSize": lit(22), "color": cor("#1B2A41")}}]},
                  extras={"visualContainerObjects": {"title": [{"properties": {"show": lit(True), "text": lit(rotulo), "fontSize": lit(10)}}],
                                                      "dropShadow": [{"properties": {"show": lit(False)}}]}})


def pagina_executiva() -> tuple[dict, list]:
    nome = "visao_executiva"
    vs = cabecalho(nome, "Alimentos são 69% das unidades; sábado e domingo vendem 11% a 26% acima de um dia médio",
                   "Visão executiva · demanda semanal por categoria e loja, e o peso de cada dia da semana")
    vs += [
        card("c_unidades", 24, 96, 240, 90, "Demanda semanal", "Unidades vendidas", "Unidades vendidas", 1),
        card("c_receita", 280, 96, 240, 90, "Demanda semanal", "Receita total", "Receita (US$)", 2),
        card("c_lojas", 536, 96, 200, 90, "Demanda semanal", "Lojas ativas", "Lojas", 3),
        card("c_series", 752, 96, 220, 90, "ABC XYZ", "Séries", "Séries (item × loja)", 4),
        visual("s_estado", "slicer", 988, 96, 268, 90, {"Values": [proj("Estados", "estado_nome")]}, "Estado", 5,
               objetos={"data": [{"properties": {"mode": lit("Dropdown")}}]}),
        visual("l_tendencia", "lineChart", 24, 196, 820, 236,
               {"Category": [proj("Demanda semanal", "data_inicio_semana")],
                "Y": [proj("Demanda semanal", "Unidades (média móvel 4s)", True)],
                "Series": [proj("Demanda semanal", "categoria_id")]},
               "Unidades por semana (média móvel de 4 semanas), por categoria", 6),
        visual("b_lojas", "clusteredBarChart", 856, 196, 400, 236,
               {"Category": [proj("Demanda semanal", "loja_id")], "Y": [proj("Demanda semanal", "Unidades vendidas", True)]},
               "Unidades por loja", 7, ordem=(campo("Demanda semanal", "Unidades vendidas", True), "Descending")),
        visual("c_dia_semana", "clusteredColumnChart", 24, 442, 820, 234,
               {"Category": [proj("Dia da semana", "dia_semana_nome")],
                "Y": [proj("Dia da semana", "Índice do dia da semana", True)],
                "Series": [proj("Dia da semana", "categoria_id")]},
               "Índice do dia da semana (1,00 = dia médio)", 8, ordem=(campo("Dia da semana", "ordem_dia_semana"), "Ascending")),
        visual("b_variacao", "clusteredBarChart", 856, 442, 400, 234,
               {"Category": [proj("Demanda semanal", "categoria_id")],
                "Y": [proj("Demanda semanal", "Variação contra o ano anterior", True)]},
               "Variação contra o ano anterior (semanas com base)", 9),
    ]
    return {"name": nome, "displayName": "Visão executiva"}, vs


def pagina_abc() -> tuple[dict, list]:
    nome = "abc_xyz_intermitencia"
    vs = cabecalho(nome, "73% das séries vendem de forma intermitente no dia, e elas carregam 49% do valor das séries A",
                   "ABC-XYZ e intermitência · o que concentra valor, o que é previsível e que método de forecast faz sentido")
    vs += [
        visual("m_abc_xyz", "pivotTable", 24, 96, 420, 250,
               {"Rows": [proj("ABC XYZ", "classe_abc")], "Columns": [proj("ABC XYZ", "classe_xyz")],
                "Values": [proj("ABC XYZ", "% do valor", True), proj("ABC XYZ", "Séries", True)]},
               "Matriz ABC × XYZ: fatia do valor e número de séries", 1,
               objetos={"subTotals": [{"properties": {"columnSubtotals": lit(False)}}]}),
        visual("c_classes", "clusteredColumnChart", 456, 96, 800, 250,
               {"Category": [proj("Classes de demanda", "classe")],
                "Y": [proj("Intermitência", "% no grão diário", True), proj("Intermitência", "% no grão semanal", True)]},
               "Classes de Syntetos-Boylan: grão diário contra semanal (% das séries)", 2,
               ordem=(campo("Classes de demanda", "ordem"), "Ascending")),
        visual("sc_adi_cv2", "scatterChart", 24, 356, 620, 320,
               {"Category": [proj("Intermitência", "serie_id")], "X": [proj("Intermitência", "ADI médio", True)],
                "Y": [proj("Intermitência", "CV² médio", True)], "Series": [proj("Intermitência", "classe_sb")]},
               "ADI × CV² por série, grão diário (eixos limitados a ADI ≤ 10 e CV² ≤ 3; cortes 1,32 e 0,49)", 3,
               objetos={"categoryAxis": [{"properties": {"start": lit(1), "end": lit(10)}}],
                        "valueAxis": [{"properties": {"start": lit(0), "end": lit(3)}}]}),
        texto("t_metodo", 656, 356, 600, 320, [
            [("O que isso muda no forecast", {"fontSize": "13pt", "fontWeight": "bold", "color": "#1B2A41"})],
            [("smooth", NEGRITO), (" (venda frequente e regular): média móvel, suavização exponencial e ETS funcionam.", CORPO)],
            [("erratic", NEGRITO), (" (frequente, tamanho variável): métodos clássicos com estoque de segurança maior.", CORPO)],
            [("intermittent", NEGRITO), (" (esparsa, tamanho estável): Croston, SBA ou TSB, que separam frequência de tamanho.", CORPO)],
            [("lumpy", NEGRITO), (" (esparsa e variável): a mais difícil; SBA/TSB ou prever no grão semanal.", CORPO)],
            [("A mesma série muda de classe com o grão: no diário 72,7% são intermittent; no semanal, 52,4% viram smooth. "
              "Planejar a reposição por semana não é só conveniência, é o que torna a demanda previsível.", CORPO)],
        ], z=4, fundo="#F3F6FA"),
    ]
    return {"name": nome, "displayName": "ABC-XYZ e intermitência"}, vs


def pagina_eventos() -> tuple[dict, list]:
    nome = "eventos_snap_preco"
    vs = cabecalho(nome, "SNAP soma 30% aos alimentos em Wisconsin; Thanksgiving tira 37% e o Natal zera as vendas",
                   "Eventos, SNAP e preço · uplift contra o mesmo dia da semana sem evento, efeito do SNAP e elasticidade aproximada")
    vs += [
        visual("b_eventos", "clusteredBarChart", 24, 96, 520, 580,
               {"Category": [proj("Eventos", "evento_nome")], "Y": [proj("Eventos", "Uplift (8 maiores e 8 menores)", True)]},
               "Uplift médio por evento: os 8 que mais sobem e os 8 que mais caem (2011–2016)", 1,
               ordem=(campo("Eventos", "Uplift (8 maiores e 8 menores)", True), "Descending"),
               objetos={"categoryAxis": [{"properties": {"fontSize": lit(8)}}],
                        "labels": [{"properties": {"show": lit(True), "fontSize": lit(8)}}]}),
        visual("c_snap", "clusteredColumnChart", 556, 96, 700, 270,
               {"Category": [proj("SNAP", "estado_id")], "Y": [proj("SNAP", "Efeito SNAP", True)],
                "Series": [proj("SNAP", "categoria_id")]},
               "Efeito do SNAP por estado e categoria", 2),
        visual("c_elasticidade", "clusteredColumnChart", 556, 376, 460, 300,
               {"Category": [proj("Preço e volume", "categoria_id")], "Y": [proj("Preço e volume", "Elasticidade mediana", True)],
                "Series": [proj("Preço e volume", "direcao_preco")]},
               "Elasticidade mediana por categoria e direção do preço", 3),
        texto("t_preco", 1028, 376, 228, 300, [
            [("Leia com cuidado", {"fontSize": "12pt", "fontWeight": "bold", "color": "#1B2A41"})],
            [("Reduções de preço vêm com mais volume (elasticidade negativa). Aumentos às vezes também, o que mostra que "
              "isto é correlação: promoção, estação e lançamento acontecem junto com a mudança de preço e o M5 não "
              "permite separar.", CORPO)],
        ], z=4, fundo="#F3F6FA"),
    ]
    return {"name": nome, "displayName": "Eventos, SNAP e preço"}, vs


def gerar_relatorio() -> None:
    escrever(RP / "definition.pbir", json.dumps({
        "$schema": f"{SCHEMA}/item/report/definitionProperties/2.0.0/schema.json", "version": "4.0",
        "datasetReference": {"byPath": {"path": f"../{NOME}.SemanticModel"}}}, indent=2) + "\n")
    d = RP / "definition"
    escrever(d / "version.json", json.dumps({"$schema": f"{SCHEMA}/item/report/definition/versionMetadata/1.0.0/schema.json",
                                             "version": "2.0.0"}, indent=2) + "\n")
    tema_base = "CY24SU10"
    versao = {"visual": "1.8.95", "report": "2.0.95", "page": "1.3.95"}
    escrever(d / "report.json", json.dumps({
        "$schema": f"{SCHEMA}/item/report/definition/report/3.0.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": tema_base, "reportVersionAtImport": versao, "type": "SharedResources"},
            "customTheme": {"name": "TemaSupplyChain.json", "reportVersionAtImport": versao, "type": "RegisteredResources"}},
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources",
             "items": [{"name": tema_base, "path": f"BaseThemes/{tema_base}.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": "TemaSupplyChain.json", "path": "TemaSupplyChain.json", "type": "CustomTheme"}]}],
        "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True,
                     "allowChangeFilterTypes": True, "useEnhancedTooltips": True}}, indent=2, ensure_ascii=False) + "\n")
    # temas
    # tema-base copiado da instalação do Desktop para powerbi/tema/base/ (o Desktop grava o mesmo arquivo no PBIP)
    destino_base = RP / "StaticResources" / "SharedResources" / "BaseThemes" / f"{tema_base}.json"
    destino_base.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(PBI / "tema" / "base" / f"{tema_base}.json", destino_base)
    (RP / "StaticResources" / "RegisteredResources").mkdir(parents=True, exist_ok=True)
    shutil.copy(PBI / "tema" / "TemaSupplyChain.json", RP / "StaticResources" / "RegisteredResources" / "TemaSupplyChain.json")
    paginas = [pagina_executiva(), pagina_abc(), pagina_eventos()]
    escrever(d / "pages" / "pages.json", json.dumps({
        "$schema": f"{SCHEMA}/item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": [p["name"] for p, _ in paginas], "activePageName": paginas[0][0]["name"]}, indent=2) + "\n")
    for p, visuais in paginas:
        escrever(d / "pages" / p["name"] / "page.json", json.dumps({
            "$schema": f"{SCHEMA}/item/report/definition/page/2.0.0/schema.json",
            "name": p["name"], "displayName": p["displayName"], "displayOption": "FitToPage",
            "height": 720, "width": 1280}, indent=2, ensure_ascii=False) + "\n")
        for v in visuais:
            escrever(d / "pages" / p["name"] / "visuals" / v["name"] / "visual.json",
                     json.dumps(v, indent=2, ensure_ascii=False) + "\n")


def gerar_medidas_md() -> None:
    md = ["# Medidas DAX", "",
          "Geradas junto com o modelo por [`tools/pbip/gerar_pbip.py`](../tools/pbip/gerar_pbip.py); a descrição de cada uma também está",
          "dentro do modelo (aparece no Power BI ao passar o mouse). O padrão geral: o trabalho pesado (windows, classificações,",
          "linhas de base) é feito no SQL/dbt, e o DAX só agrega o que já vem pronto, respeitando o filtro do usuário.", ""]
    pasta_atual = None
    for (tabela, nome, dax, fmt, pasta, desc, porque) in MEDIDAS:
        if pasta != pasta_atual:
            md += [f"## {pasta}", ""]
            pasta_atual = pasta
        md += [f"### {nome}", "", f"**O que mede:** {desc}", "", f"Tabela: `{tabela}` · formato: `{fmt}`", "",
               "```dax", dax, "```", "", f"**Por que assim:** {porque}", ""]
    escrever(PBI / "MEDIDAS.md", "\n".join(md))


def main() -> int:
    meta = colunas_do_databricks()
    for d in (SM / "definition", RP / "definition"):
        if d.exists():
            shutil.rmtree(d)
    gerar_modelo(meta)
    gerar_relatorio()
    gerar_medidas_md()
    escrever(PBI / f"{NOME}.pbip", json.dumps({
        "$schema": f"{SCHEMA}/pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
        "artifacts": [{"report": {"path": f"{NOME}.Report"}}], "settings": {"enableAutoRecovery": True}}, indent=2) + "\n")
    print(f"PBIP gerado em {PBI.relative_to(RAIZ).as_posix()}: {len(TABELAS) + 1} tabelas, {len(MEDIDAS)} medidas, 3 páginas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
