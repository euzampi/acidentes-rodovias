# Onde se morre nas rodovias federais?

Análise dos acidentes registrados pela **Polícia Rodoviária Federal (PRF)** nas BRs de 2024 a 2026, com preparação dos dados em **Python** e painel em **Power BI**.

![Visão geral](imagens/1_visao_geral.jpg)

## Resultados

| Indicador | Valor |
|---|---|
| Acidentes registrados | 206.943 |
| Mortos | 17.346 |
| Mortos a cada 100 acidentes | 8,4 |

- **Colisão frontal é o tipo de acidente mais letal:** 40,6 mortos a cada 100 acidentes, seguida do atropelamento de pedestre (30,0).
- **A noite pesa mais:** acidentes em plena noite são 35% do total, mas respondem por 48% das mortes (11,7 mortos a cada 100 acidentes, contra 5,9 de dia).
- **O pior horário é o fim do dia de domingo:** 308 mortos às 19h e 305 às 18h. Sábado e domingo à noite concentram as células mais escuras do mapa de calor.
- **Minas Gerais lidera em mortes** (2.221), seguida de Paraná (1.684) e Bahia (1.678).
- **O trecho mais perigoso** é a BR-381 entre o km 80 e o km 90 em SP, com 42 mortos no período.
- Trechos com poucos acidentes podem ter letalidade muito alta (ex.: 250 mortos a cada 100 acidentes). Isso vem de amostra pequena com acidentes de muitas vítimas, por isso o ranking usa o total de mortos.

![Onde e quando](imagens/2_onde_e_quando.jpg)

![Trechos críticos](imagens/3_trechos_criticos.jpg)

## O que foi feito em cada ferramenta

| Ferramenta | O que fiz |
|---|---|
| **Python (pandas)** no VS Code | `preparar.py` junta os arquivos anuais da PRF (zip), trata dois formatos de data e de encoding, converte vírgula decimal, limpa coordenadas fora do Brasil e cria colunas para o painel (trecho de 10 km, dia da semana, flag de acidente com morte). `explorar.py` responde as primeiras perguntas antes do Power BI. |
| **Power Query** | Tipos de dados com localidade (Inglês EUA para km, latitude e longitude, evitando valores 10x maiores). |
| **Modelagem** | Tabela Calendario relacionada à base (1:*), ordenação do dia da semana, coluna `trecho_uf` (o km reinicia em cada estado). |
| **DAX** | Tabela de medidas organizada em pastas: letalidade, `SAMEPERIODLASTYEAR` para comparar com o ano anterior, `RANKX` com `ALLSELECTED` para o ranking de trechos e medidas de texto para os cartões. Veja [medidas.dax](medidas.dax). |
| **Power BI (visual)** | Tema próprio (`painel/tema_rodovias.json`), fundos desenhados fora do Power BI, mapa, matriz como mapa de calor com formatação condicional, filtros de ano e UF. |

## Como reproduzir

1. Baixe os arquivos **"Agrupados por ocorrência"** de 2024, 2025 e 2026 em [Dados Abertos da PRF](https://www.gov.br/prf/pt-br/acesso-a-informacao/dados-abertos/dados-abertos-da-prf) e salve em `dados/brutos/`.
2. `pip install -r requirements.txt`
3. `python preparar.py` (gera `saida/acidentes.csv`) e `python explorar.py`
4. Abra `acidentes.pbix` no Power BI Desktop e aponte a fonte para o seu `saida/acidentes.csv` (Transformar dados > Configurações da fonte de dados).

## Estrutura

```
preparar.py          limpeza e junção dos arquivos da PRF
explorar.py          primeiras perguntas com pandas
acidentes.pbix       painel com 3 páginas
medidas.dax          todas as medidas DAX
painel/              tema JSON e imagens de fundo
imagens/             prints do painel
```

Fonte dos dados: Polícia Rodoviária Federal, dados abertos (datatran). Os dados de 2026 vão até a última atualização publicada pela PRF.
