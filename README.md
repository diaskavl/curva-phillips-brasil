# Curva de Phillips no Brasil — etapa empírica

Este repositório contém a primeira etapa econométrica do TG. O objetivo é estimar
versões híbridas da Curva de Phillips brasileira e verificar se os resultados mudam
quando alteramos a medida de ociosidade, o alinhamento das expectativas e a
frequência da inflação.

Os resultados são exploratórios e representam associações condicionais. Eles não
devem ser interpretados como efeitos causais.

## 1. Base de dados

A base trimestral cobre `2012Q1–2026Q1`. Após a criação das defasagens, os modelos
utilizam 56 observações nos modelos em 12 meses e 55 nos modelos trimestrais.

| Variável | Significado | Fonte |
|---|---|---|
| `inflation_yoy` | IPCA acumulado em quatro trimestres | IBGE/SIDRA |
| `inflation_lag1` | IPCA acumulado em 12 meses defasado um trimestre | Construção própria |
| `expected_ipca_12m` | Mediana Focus para o IPCA dos próximos 12 meses | BCB/Focus |
| `output_gap` | Hiato do produto | PIB/IBGE e filtro de tendência |
| `unemployment_gap` | Desemprego observado menos tendência | PNAD Contínua/IBGE |
| `fx_depreciation_yoy` | Depreciação cambial acumulada em 12 meses | BCB/SGS 1 |
| `monitored_inflation_yoy` | Inflação de preços administrados em 12 meses | BCB/SGS 4449 |

Os arquivos originais estão em `data/raw/`. A série mensal de preços administrados
foi preservada em `data/raw/monitored_monthly_sgs4449.csv`.

## 2. Modelo econométrico

A especificação ampliada é:

```text
inflação_t = constante
           + α inflação_t-1
           + β expectativa_t
           + γ hiato_t
           + δ câmbio_t
           + θ preços_administrados_t
           + erro_t
```

O hiato do produto e o hiato do desemprego são usados em modelos alternativos,
evitando colocar duas proxies de ociosidade simultaneamente. Todos os modelos são
estimados por mínimos quadrados ordinários. A inferência usa erros-padrão
HAC/Newey–West: quatro defasagens nos modelos acumulados em 12 meses e uma nos
modelos trimestrais.

## 3. O que cada código faz

### `src/estimate_phillips.py`

1. Lê `data/raw/phillips_model_sample.csv`.
2. Verifica colunas, duplicidades, lacunas trimestrais, ausências e valores não
   finitos.
3. Estima quatro modelos: produto básico, produto ampliado, desemprego básico e
   desemprego ampliado.
4. Calcula erros HAC, intervalos de confiança e medidas de ajuste.
5. Executa Durbin–Watson, Breusch–Godfrey, Breusch–Pagan, Jarque–Bera e RESET.
6. Calcula VIF para multicolinearidade.
7. Exporta tabelas, resumos completos e gráfico observado versus ajustado.

### `src/robustness_timing_frequency.py`

1. Defasa a expectativa Focus em um trimestre, para usar informação previamente
   disponível.
2. Calcula a inflação trimestral não sobreposta pelo índice do IPCA.
3. Converte a expectativa anual para taxa trimestral equivalente:
   `100 × [(1 + expectativa/100)^(1/4) − 1]`.
4. Calcula a variação cambial trimestral.
5. Compõe as três variações mensais dos preços administrados em cada trimestre.
6. Compara modelos em 12 meses e trimestrais, usando produto e desemprego.
7. Exporta as séries construídas, coeficientes, ajuste, diagnósticos e resumos.

## 4. Resultados dos modelos iniciais

### 4.1 Ajuste

| Modelo | N | R² | R² ajustado | AIC | BIC |
|---|---:|---:|---:|---:|---:|
| Produto básico | 56 | 0,8175 | 0,8070 | 168,72 | 176,82 |
| Produto ampliado | 56 | 0,9167 | 0,9084 | 128,77 | 140,92 |
| Desemprego básico | 56 | 0,8316 | 0,8219 | 164,22 | 172,32 |
| Desemprego ampliado | 56 | 0,9217 | 0,9139 | 125,34 | 137,49 |

### 4.2 Coeficientes com erros HAC

| Modelo | Variável | Coeficiente | Erro HAC | Valor-p HAC |
|---|---|---:|---:|---:|
| Produto básico | Constante | -1,5762 | 0,6223 | 0,0144 |
| Produto básico | Inflação defasada | 0,6529 | 0,1068 | <0,0001 |
| Produto básico | Expectativa Focus | 0,7332 | 0,1966 | 0,0005 |
| Produto básico | Hiato do produto | -0,0321 | 0,0760 | 0,6743 |
| Produto ampliado | Constante | -1,5663 | 0,5865 | 0,0102 |
| Produto ampliado | Inflação defasada | 0,5491 | 0,0590 | <0,0001 |
| Produto ampliado | Expectativa Focus | 0,6447 | 0,1016 | <0,0001 |
| Produto ampliado | Hiato do produto | 0,0096 | 0,0427 | 0,8223 |
| Produto ampliado | Depreciação cambial | -0,0049 | 0,0086 | 0,5744 |
| Produto ampliado | Preços administrados | 0,1666 | 0,0261 | <0,0001 |
| Desemprego básico | Constante | -1,9071 | 0,6061 | 0,0027 |
| Desemprego básico | Inflação defasada | 0,6608 | 0,0987 | <0,0001 |
| Desemprego básico | Expectativa Focus | 0,7923 | 0,1608 | <0,0001 |
| Desemprego básico | Hiato do desemprego | 0,2610 | 0,2102 | 0,2199 |
| Desemprego ampliado | Constante | -1,8395 | 0,4311 | <0,0001 |
| Desemprego ampliado | Inflação defasada | 0,5473 | 0,0616 | <0,0001 |
| Desemprego ampliado | Expectativa Focus | 0,7120 | 0,0591 | <0,0001 |
| Desemprego ampliado | Hiato do desemprego | 0,1542 | 0,1654 | 0,3559 |
| Desemprego ampliado | Depreciação cambial | -0,0045 | 0,0074 | 0,5445 |
| Desemprego ampliado | Preços administrados | 0,1600 | 0,0212 | <0,0001 |

Os valores com precisão integral e intervalos de confiança estão em
`outputs/coeficientes_hac.csv`.

### 4.3 Diagnósticos iniciais

| Modelo | Durbin–Watson | BG p | BP p | JB p | RESET p |
|---|---:|---:|---:|---:|---:|
| Produto básico | 1,0882 | 0,0002 | 0,0103 | 0,5543 | 0,0880 |
| Produto ampliado | 0,9690 | <0,0001 | 0,6722 | 0,1912 | 0,1299 |
| Desemprego básico | 1,1722 | 0,0021 | 0,0055 | 0,8752 | 0,0278 |
| Desemprego ampliado | 1,0369 | 0,0001 | 0,0227 | 0,8771 | 0,2571 |

O Breusch–Godfrey rejeita ausência de autocorrelação nos quatro modelos. Essa é a
principal limitação da primeira especificação. Jarque–Bera não rejeita normalidade.
Breusch–Pagan indica heterocedasticidade em três modelos, mas não no produto
ampliado. Os erros HAC reduzem o problema para a inferência, embora não eliminem a
dinâmica presente nos resíduos.

Todos os VIF são inferiores a 2,8. Não há sinal de multicolinearidade grave.

## 5. Robustez: alinhamento e frequência

Os modelos `yoy` usam inflação acumulada em 12 meses e expectativa defasada. Os
modelos `qoq` usam inflação, câmbio e administrados trimestrais não sobrepostos,
além da expectativa defasada convertida para equivalente trimestral.

### 5.1 Ajuste

| Modelo | N | R² | R² ajustado | AIC | BIC |
|---|---:|---:|---:|---:|---:|
| 12 meses — produto | 56 | 0,8871 | 0,8758 | 145,83 | 157,98 |
| 12 meses — desemprego | 56 | 0,8815 | 0,8696 | 148,55 | 160,71 |
| Trimestral — produto | 55 | 0,5923 | 0,5507 | 111,55 | 123,60 |
| Trimestral — desemprego | 55 | 0,5909 | 0,5491 | 111,75 | 123,79 |

Os R² de frequências diferentes não devem ser comparados mecanicamente, pois a
variância da variável dependente também muda.

### 5.2 Todos os coeficientes da robustez

| Modelo | Variável | Coef. | Erro HAC | p HAC | IC 95% |
|---|---|---:|---:|---:|---:|
| 12m produto | Constante | -0,1357 | 0,7240 | 0,8521 | [-1,5899; 1,3185] |
| 12m produto | Inflação defasada | 0,7096 | 0,0813 | <0,0001 | [0,5464; 0,8728] |
| 12m produto | Expectativa defasada | 0,1286 | 0,1854 | 0,4913 | [-0,2439; 0,5010] |
| 12m produto | Hiato do produto | 0,1114 | 0,0452 | 0,0173 | [0,0206; 0,2023] |
| 12m produto | Câmbio 12m | 0,0071 | 0,0091 | 0,4398 | [-0,0112; 0,0253] |
| 12m produto | Administrados 12m | 0,1734 | 0,0316 | <0,0001 | [0,1098; 0,2369] |
| 12m desemprego | Constante | -0,6363 | 0,5341 | 0,2392 | [-1,7090; 0,4365] |
| 12m desemprego | Inflação defasada | 0,6448 | 0,0745 | <0,0001 | [0,4951; 0,7944] |
| 12m desemprego | Expectativa defasada | 0,3189 | 0,1574 | 0,0481 | [0,0028; 0,6350] |
| 12m desemprego | Hiato do desemprego | 0,0947 | 0,1781 | 0,5972 | [-0,2630; 0,4525] |
| 12m desemprego | Câmbio 12m | 0,0042 | 0,0089 | 0,6390 | [-0,0136; 0,0220] |
| 12m desemprego | Administrados 12m | 0,1713 | 0,0286 | <0,0001 | [0,1139; 0,2287] |
| Trimestral produto | Constante | -0,1052 | 0,4191 | 0,8028 | [-0,9474; 0,7370] |
| Trimestral produto | Inflação defasada | 0,1211 | 0,1171 | 0,3061 | [-0,1142; 0,3564] |
| Trimestral produto | Expectativa defasada | 0,7652 | 0,3860 | 0,0531 | [-0,0106; 1,5409] |
| Trimestral produto | Hiato do produto | 0,0211 | 0,0284 | 0,4608 | [-0,0359; 0,0781] |
| Trimestral produto | Câmbio trimestral | -0,0158 | 0,0088 | 0,0789 | [-0,0334; 0,0019] |
| Trimestral produto | Administrados trimestrais | 0,2984 | 0,0299 | <0,0001 | [0,2383; 0,3584] |
| Trimestral desemprego | Constante | -0,2051 | 0,4389 | 0,6423 | [-1,0870; 0,6768] |
| Trimestral desemprego | Inflação defasada | 0,1069 | 0,1341 | 0,4292 | [-0,1626; 0,3765] |
| Trimestral desemprego | Expectativa defasada | 0,8661 | 0,4478 | 0,0589 | [-0,0337; 1,7660] |
| Trimestral desemprego | Hiato do desemprego | 0,0236 | 0,0922 | 0,7987 | [-0,1616; 0,2089] |
| Trimestral desemprego | Câmbio trimestral | -0,0148 | 0,0093 | 0,1183 | [-0,0334; 0,0039] |
| Trimestral desemprego | Administrados trimestrais | 0,2992 | 0,0304 | <0,0001 | [0,2381; 0,3602] |

### 5.3 Diagnósticos da robustez

| Modelo | Durbin–Watson | BG p | BP p | JB p | RESET p |
|---|---:|---:|---:|---:|---:|
| 12 meses — produto | 1,4275 | <0,0001 | 0,0239 | 0,3498 | 0,3364 |
| 12 meses — desemprego | 1,3772 | <0,0001 | 0,0053 | 0,2350 | 0,8898 |
| Trimestral — produto | 1,5225 | 0,0070 | 0,1051 | 0,5136 | 0,7911 |
| Trimestral — desemprego | 1,5310 | 0,0050 | 0,1366 | 0,4480 | 0,8191 |

A frequência trimestral melhora Durbin–Watson e elimina a evidência de
heterocedasticidade a 5%, mas o Breusch–Godfrey ainda detecta autocorrelação.

## 6. Interpretação preliminar

- A persistência da inflação é forte nos modelos de 12 meses, mas deixa de ser
  significativa nos modelos trimestrais.
- Expectativas defasadas são significativas no modelo de desemprego em 12 meses e
  ficam próximas de 5% nos modelos trimestrais.
- Preços administrados são positivos e significativos em todas as especificações.
- O câmbio não é significativo a 5%; no modelo trimestral com produto, fica próximo
  de 10%, mas com sinal negativo.
- O hiato do desemprego não é significativo e apresenta sinal positivo em todas as
  versões.
- O hiato do produto é significativo apenas no modelo de 12 meses com expectativa
  alinhada. Ele deixa de ser significativo na frequência trimestral; portanto, o
  resultado não é robusto à frequência.

Não se deve concluir, nesta etapa, que “não existe Curva de Phillips”. A amostra é
curta, contém pandemia e outras quebras, os hiatos são não observáveis e a dinâmica
dos resíduos ainda precisa ser modelada.

## 7. Arquivos de saída

| Arquivo | Conteúdo |
|---|---|
| `outputs/coeficientes_hac.csv` | Coeficientes, erros HAC, testes e IC dos modelos iniciais |
| `outputs/ajuste_modelos.csv` | N, R², R² ajustado, AIC e BIC |
| `outputs/diagnosticos.csv` | Testes dos resíduos |
| `outputs/vif.csv` | Fatores de inflação da variância |
| `outputs/correlacoes.csv` | Matriz de correlações |
| `outputs/estatisticas_descritivas.csv` | Estatísticas descritivas |
| `outputs/resumo_*.txt` | Saída econométrica completa de cada modelo |
| `outputs/inflacao_observada_ajustada.png` | Inflação observada e valores ajustados |
| `outputs/robustness_timing_frequency/coeficientes_comparacao.csv` | Coeficientes da robustez |
| `outputs/robustness_timing_frequency/ajuste_comparacao.csv` | Ajuste dos modelos de robustez |
| `outputs/robustness_timing_frequency/diagnosticos_comparacao.csv` | Diagnósticos da robustez |
| `outputs/robustness_timing_frequency/series_trimestrais_construidas.csv` | Novas séries trimestrais |
| `outputs/robustness_timing_frequency/amostras_e_alinhamento.csv` | Período, N e HAC de cada modelo |

## 8. Como reproduzir

```powershell
python -m pip install -r requirements.txt
python src/estimate_phillips.py
python src/robustness_timing_frequency.py
```

As rotinas não modificam os CSVs originais. Elas reconstroem todas as saídas nas
pastas `outputs/` e `outputs/robustness_timing_frequency/`.

## 9. Modelo separado de choques externos de oferta

Por sugestão do orientador, `src/external_supply_shocks.py` acrescenta três
controles externos: preço do Brent, inflação dos EUA e índice agregado de preços
agrícolas. Brent e agricultura vêm da Pink Sheet do Banco Mundial; o CPI-U vem do
BLS, por meio do FRED. As séries mensais são convertidas em médias trimestrais e
depois em variações de quatro trimestres.

São estimadas versões com produto e desemprego. Os modelos `oferta_externa`
incluem apenas os três novos choques além dos componentes tradicionais; os modelos
`oferta_completa` também preservam câmbio e preços administrados. A expectativa
Focus entra defasada em um trimestre e a inferência usa HAC com quatro defasagens.

```powershell
python src/external_supply_shocks.py
```

As saídas são gravadas em `outputs/external_supply_shocks/`. Os metadados e datas
de extração estão em `data/raw/external_series_metadata.csv`.

### 9.1 Resultados dos choques externos

| Modelo | N | R² | R² ajustado | AIC | BIC |
|---|---:|---:|---:|---:|---:|
| Externo — produto | 56 | 0,8390 | 0,8193 | 167,69 | 181,87 |
| Externo — desemprego | 56 | 0,8372 | 0,8172 | 168,34 | 182,51 |
| Completo — produto | 56 | 0,9320 | 0,9204 | 123,44 | 141,67 |
| Completo — desemprego | 56 | 0,9250 | 0,9123 | 128,89 | 147,12 |

Coeficientes dos novos controles e dos hiatos:

| Modelo | Variável | Coeficiente | Valor-p HAC |
|---|---|---:|---:|
| Externo — produto | Hiato do produto | 0,1339 | 0,0274 |
| Externo — produto | Brent | -0,0035 | 0,6356 |
| Externo — produto | Inflação dos EUA | -0,2233 | 0,0771 |
| Externo — produto | Índice agrícola | 0,0906 | 0,0003 |
| Externo — desemprego | Hiato do desemprego | -0,2309 | 0,1528 |
| Externo — desemprego | Brent | 0,0005 | 0,9285 |
| Externo — desemprego | Inflação dos EUA | -0,2561 | 0,0404 |
| Externo — desemprego | Índice agrícola | 0,1002 | 0,0009 |
| Completo — produto | Hiato do produto | 0,1222 | 0,0173 |
| Completo — produto | Brent | -0,0131 | 0,0639 |
| Completo — produto | Inflação dos EUA | 0,0554 | 0,5682 |
| Completo — produto | Índice agrícola | 0,0829 | <0,0001 |
| Completo — desemprego | Hiato do desemprego | -0,0504 | 0,6274 |
| Completo — desemprego | Brent | -0,0105 | 0,1657 |
| Completo — desemprego | Inflação dos EUA | 0,0855 | 0,3613 |
| Completo — desemprego | Índice agrícola | 0,0813 | 0,0003 |

O índice agrícola é positivo e significativo nas quatro especificações. Brent não
é significativo a 5%, e a inflação dos EUA perde significância e muda de sinal
quando câmbio e administrados são incluídos. Esses dois efeitos, portanto, não são
robustos. O hiato do produto é positivo e significativo nos dois modelos, enquanto
o hiato do desemprego passa a apresentar o sinal negativo teoricamente esperado,
mas permanece não significativo.

O modelo completo com produto apresenta Durbin–Watson de 1,91, uma melhora
relevante, mas o Breusch–Godfrey ainda rejeita ausência de autocorrelação de até
quarta ordem (`p=0,0014`). Os maiores VIF ficam entre 5 e 6,5, sobretudo para
inflação passada e expectativas. Há multicolinearidade moderada, mas não extrema.

Os resultados integrais estão em:

- `outputs/external_supply_shocks/coeficientes_choques_externos.csv`;
- `outputs/external_supply_shocks/ajuste_choques_externos.csv`;
- `outputs/external_supply_shocks/diagnosticos_choques_externos.csv`;
- `outputs/external_supply_shocks/vif_choques_externos.csv`;
- `outputs/external_supply_shocks/series_choques_externos.csv`;
- `outputs/external_supply_shocks/resumo_*.txt`.

Os gráficos ficam em `outputs/external_supply_shocks/graficos/`: evolução dos
choques, IPCA versus índice agrícola, valores observados versus ajustados,
coeficientes com intervalos HAC e relação parcial do índice agrícola com o IPCA.

### 9.2 Visualizações dos resultados

#### IPCA observado e ajustado

O gráfico compara a inflação efetivamente observada com os valores previstos pelo
modelo completo que utiliza o hiato do produto.

![IPCA observado e ajustado](outputs/external_supply_shocks/graficos/03_ipca_observado_ajustado.png)

#### Coeficientes e intervalos de confiança

Os pontos representam os coeficientes do modelo completo com produto. As barras
mostram os intervalos de confiança de 95% calculados com a matriz HAC. Quando o
intervalo cruza zero, não se rejeita a hipótese de coeficiente nulo a 5%.

![Coeficientes e intervalos HAC](outputs/external_supply_shocks/graficos/04_coeficientes_hac.png)

#### Relação parcial entre commodities agrícolas e IPCA

Os dois eixos apresentam resíduos depois de retirar o efeito dos demais regressores
do modelo completo. A inclinação positiva corresponde ao coeficiente parcial do
índice agrícola. O gráfico não representa uma relação causal.

![Relação parcial entre índice agrícola e IPCA](outputs/external_supply_shocks/graficos/05_relacao_parcial_indice_agricola.png)

#### Choques externos padronizados

As séries foram centralizadas e divididas por seus desvios-padrão. A padronização
permite comparar movimentos de Brent, commodities agrícolas e inflação americana,
que originalmente possuem escalas e volatilidades muito diferentes.

![Choques externos padronizados](outputs/external_supply_shocks/graficos/01b_choques_externos_padronizados.png)
