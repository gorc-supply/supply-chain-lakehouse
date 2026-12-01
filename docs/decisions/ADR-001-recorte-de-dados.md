# ADR-001 — Recorte de dados: os 3 estados (10 lojas, 30.490 séries)

- **Data:** 01/12/2026
- **Status:** aceito

## Contexto

O M5 em formato longo tem 30.490 séries × 1.941 dias ≈ 59 milhões de linhas. A Free Edition tem um único SQL
warehouse 2X-Small e uma cota diária de uso justo; se a cota estourar, o compute para pelo resto do dia. O PROMPT
mandava carregar o bronze inteiro, recortar só no staging por uma var (`m5_estados`, padrão Califórnia), fazer um
piloto com `CA_1`, medir, e só então decidir.

## O que medi

Todas as execuções são `dbt build` completos (modelos + 98 testes de dados + 1 unit test), do staging aos marts,
no mesmo warehouse, em 01/12/2026. Logs em `docs/resultados/`.

| Execução | Recorte | Linhas no fato | Tempo total | Fato (`fct_vendas_diarias`) | Resultado | Log |
|---|---|---:|---:|---:|---|---|
| Piloto | `CA_1` (1 loja, 3.049 séries), fonte evaluation | 5.918.109 (3.049 × 1.941) | 3 min 28 s | 27,2 s | 115 OK | [piloto](../resultados/dbt-build-piloto-ca1.txt) |
| Califórnia | `CA` (4 lojas, 12.196 séries), fonte validation | 23.330.948 | 3 min 14 s | 37,9 s | 121 OK | [CA](../resultados/dbt-build-ca-validation.txt) |
| 3 estados | `CA`, `TX`, `WI` (10 lojas, 30.490 séries), fonte validation | 58.327.370 | 3 min 26 s | 51,2 s | 121 OK | [3 estados](../resultados/dbt-build-3estados-validation.txt) |
| 3 estados, incremental | mesmo, fonte evaluation (+28 dias) | 59.181.090 | 2 min 49 s | 17,7 s | 121 OK | [final](../resultados/dbt-build-final.txt) |

O piloto foi o mais lento porque pegou o warehouse frio. Entre CA e os 3 estados, o tempo total quase não mudou: o
grosso do build são os ~100 testes e as tabelas pequenas, cada um com 1–2 s de latência fixa, não o volume.
O compute não foi interrompido por cota em nenhuma execução (não há painel de consumo da cota na Free Edition para medir quanto sobrou).

## Decisão

- Padrão `m5_estados: ['CA', 'TX', 'WI']` e `m5_lojas: []`: o M5 inteiro.
- A var continua existindo e funcionando (o piloto prova), para quem quiser rodar menor, e o filtro segue sendo
  aplicado no staging **antes** do UNPIVOT.
- Com os 3 estados, o efeito do SNAP e dos eventos fica comparável entre estados, que era uma pergunta do mart de
  sazonalidade que a Califórnia sozinha não responderia.

## Consequências

- O Power BI importa só marts agregados (no máximo dezenas de milhares de linhas por tabela), nunca o fato.
- O `mart_forecast_input` (59 milhões de linhas) é uma view; o export para o Forecast Lab é por loja e com filtros.
- Se a cota apertar no futuro, a primeira alavanca é voltar `m5_estados` para `['CA']`, sem mudar nenhum modelo.
