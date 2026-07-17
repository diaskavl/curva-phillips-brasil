# Curva de Phillips no Brasil: persistência inflacionária, expectativas e choques externos de oferta

## Uma aplicação empírica com dados trimestrais de 2012 a 2026

A inflação brasileira pode ser explicada pelo nível de ociosidade da economia? Em
que medida inflação passada, expectativas, câmbio, preços administrados e choques
internacionais ajudam a compreender sua dinâmica?

Essas perguntas orientam a etapa empírica do meu Trabalho de Graduação em Ciências
Econômicas. O objetivo é estimar versões híbridas da Curva de Phillips para o
Brasil e avaliar a estabilidade dos resultados diante de diferentes medidas de
ociosidade, frequências e controles de oferta.

Este texto apresenta resultados preliminares. Os coeficientes devem ser
interpretados como associações condicionais, e não como efeitos causais.

## 1. Fundamentação do modelo

Uma representação tradicional da Curva de Phillips com expectativas é:

$$
\pi_t = \pi_t^e-\beta(u_t-u_t^n)+\vartheta_t,
$$

em que $\pi_t$ é a inflação, $\pi_t^e$ é a inflação esperada,
$(u_t-u_t^n)$ representa o hiato do desemprego e $\vartheta_t$ reúne choques de
oferta. Pela formulação teórica, espera-se $\beta>0$, de forma que desemprego
acima de seu nível estrutural esteja associado a menor inflação.

Na formulação novo-keynesiana, a ociosidade pode ser representada pelo hiato do
produto:

$$
\pi_t=\beta E_t(\pi_{t+1})+\kappa x_t+\nu_t,
$$

em que $x_t$ é o desvio do produto em relação ao potencial. Nesse caso, espera-se
$\kappa>0$.

Para incorporar a persistência característica da inflação brasileira, foi usada
uma especificação híbrida:

$$
\pi_t=\alpha_0+\alpha_1\pi_{t-1}+\alpha_2E_{t-1}(\pi)
+\alpha_3 h_t+\alpha_4\Delta e_t+\alpha_5\pi_t^{adm}+\varepsilon_t,
$$

na qual:

- $\pi_{t-1}$ representa a inércia inflacionária;
- $E_{t-1}(\pi)$ é a expectativa Focus conhecida no trimestre anterior;
- $h_t$ é, alternativamente, o hiato do produto ou do desemprego;
- $\Delta e_t$ representa a depreciação cambial;
- $\pi_t^{adm}$ é a inflação de preços administrados.

O hiato do produto e o hiato do desemprego não são incluídos simultaneamente.
Eles são usados em modelos alternativos para evitar sobreposição entre duas
medidas do mesmo estado cíclico.

## 2. Dados e transformações

A amostra é trimestral e cobre `2012T1–2026T1`. Após as defasagens, os modelos
principais possuem 56 observações, de `2012T2` a `2026T1`.

As principais fontes são:

- IPCA, PIB e desocupação: IBGE;
- expectativas Focus, câmbio e preços administrados: Banco Central do Brasil;
- Brent e índice de commodities agrícolas: Pink Sheet do Banco Mundial;
- CPI-U dos Estados Unidos: Bureau of Labor Statistics, distribuído pelo FRED.

A inflação brasileira acumulada em 12 meses foi calculada por:

$$
\pi_t^{12m}=100\left(\frac{IPCA_t}{IPCA_{t-4}}-1\right).
$$

Na análise de robustez, também foi utilizada inflação trimestral não sobreposta:

$$
\pi_t^{tri}=100\left(\frac{IPCA_t}{IPCA_{t-1}}-1\right).
$$

A expectativa Focus para 12 meses foi defasada em um trimestre. Nos modelos
trimestrais, ela foi convertida em uma taxa trimestral equivalente:

$$
E_{t-1}(\pi^{tri})=100\left[\left(1+rac{E_{t-1}(\pi^{12m})}{100}\right)^{1/4}-1\right].
$$

Brent, índice agrícola e CPI americano foram convertidos de frequência mensal para
médias trimestrais. Em seguida, foram calculadas suas variações em quatro
trimestres:

$$
\Delta z_t^{12m}=100\left(\frac{z_t}{z_{t-4}}-1\right).
$$

**[INSERIR GRÁFICO 1 AQUI — Choques externos padronizados]**

![Choques externos padronizados](outputs/external_supply_shocks/graficos/01b_choques_externos_padronizados.png)

*Figura 1 — Evolução padronizada do Brent, do índice de commodities agrícolas e
da inflação dos Estados Unidos. Cada série foi centralizada e dividida por seu
desvio-padrão, permitindo a comparação de variáveis com escalas distintas. Fonte:
elaboração própria com dados do Banco Mundial e BLS/FRED.*

## 3. Método de estimação

Os modelos foram estimados por mínimos quadrados ordinários. Como várias séries
são variações acumuladas em quatro trimestres, há sobreposição temporal capaz de
induzir autocorrelação. Por isso, a inferência utiliza erros-padrão
HAC/Newey–West com quatro defasagens.

Foram avaliados:

- Durbin–Watson e Breusch–Godfrey para autocorrelação;
- Breusch–Pagan para heterocedasticidade;
- Jarque–Bera para normalidade dos resíduos;
- Ramsey RESET para forma funcional;
- VIF para multicolinearidade.

## 4. Modelo híbrido inicial

Os dois modelos ampliados estimados foram:

$$
\pi_t=\alpha_0+\alpha_1\pi_{t-1}+\alpha_2E_t(\pi)
+\alpha_3x_t+\alpha_4\Delta e_t+\alpha_5\pi_t^{adm}+\varepsilon_t,
$$

e

$$
\pi_t=\alpha_0+\alpha_1\pi_{t-1}+\alpha_2E_t(\pi)
+\alpha_3(u_t-u_t^*)+\alpha_4\Delta e_t+\alpha_5\pi_t^{adm}+\varepsilon_t.
$$

### Resultados dos modelos ampliados iniciais

| Variável | Produto: coef. | Produto: p HAC | Desemprego: coef. | Desemprego: p HAC |
|---|---:|---:|---:|---:|
| Constante | -1,5663 | 0,0102 | -1,8395 | <0,0001 |
| Inflação defasada | 0,5491 | <0,0001 | 0,5473 | <0,0001 |
| Expectativa Focus | 0,6447 | <0,0001 | 0,7120 | <0,0001 |
| Hiato do produto | 0,0096 | 0,8223 | — | — |
| Hiato do desemprego | — | — | 0,1542 | 0,3559 |
| Depreciação cambial | -0,0049 | 0,5744 | -0,0045 | 0,5445 |
| Preços administrados | 0,1666 | <0,0001 | 0,1600 | <0,0001 |

O modelo com produto apresentou $R^2=0{,}9167$ e $R^2$ ajustado de `0,9084`.
No modelo com desemprego, os valores foram `0,9217` e `0,9139`.

Inflação passada, expectativas e preços administrados aparecem positivos e
estatisticamente significativos. Os hiatos e o câmbio não são significativos nessa
primeira especificação.

O elevado $R^2$ deve ser interpretado com cautela. A variável dependente e a
inflação defasada são acumuladas em 12 meses e compartilham três trimestres em sua
construção. Além disso, preços administrados são um componente do próprio IPCA.

## 5. Robustez temporal

Para reduzir a simultaneidade informacional, a expectativa foi defasada. Também
foram estimados modelos com inflação trimestral não sobreposta.

| Modelo | Hiato | Coeficiente | Valor-p HAC |
|---|---|---:|---:|
| Inflação 12m | Produto | 0,1114 | 0,0173 |
| Inflação 12m | Desemprego | 0,0947 | 0,5972 |
| Inflação trimestral | Produto | 0,0211 | 0,4608 |
| Inflação trimestral | Desemprego | 0,0236 | 0,7987 |

O hiato do produto torna-se positivo e significativo no modelo de 12 meses com
expectativa defasada, mas perde significância quando se utiliza inflação
trimestral. Portanto, sua significância não é robusta à frequência. O hiato do
desemprego permanece não significativo.

A mudança para inflação trimestral elevou o Durbin–Watson de aproximadamente `1,0`
para `1,52`. Entretanto, Breusch–Godfrey ainda rejeitou ausência de autocorrelação,
com valores-p de `0,0070` e `0,0050`.

## 6. Extensão com choques externos de oferta

Por sugestão do meu orientador, professor Eduardo Tonooka, foi estimado um bloco
separado com preço do Brent, inflação americana e índice agregado de commodities
agrícolas:

$$
\begin{aligned}
\pi_t =\;&\alpha_0+\alpha_1\pi_{t-1}+\alpha_2E_{t-1}(\pi)
+\alpha_3h_t+\alpha_4\Delta e_t+\alpha_5\pi_t^{adm}\\
&+\alpha_6\Delta p_t^{Brent}+\alpha_7\pi_t^{EUA}
+\alpha_8\Delta p_t^{agr}+\varepsilon_t.
\end{aligned}
$$

Foram estimadas versões externas, sem câmbio e administrados, e versões completas,
que preservam esses controles domésticos.

### Modelo completo com hiato do produto

| Variável | Coeficiente | Erro HAC | Valor-p HAC |
|---|---:|---:|---:|
| Constante | -1,4948 | 0,5633 | 0,0108 |
| Inflação defasada | 0,5220 | 0,1097 | <0,0001 |
| Expectativa defasada | 0,6024 | 0,1719 | 0,0010 |
| Hiato do produto | 0,1222 | 0,0495 | 0,0173 |
| Depreciação cambial | 0,0066 | 0,0062 | 0,2939 |
| Preços administrados | 0,1724 | 0,0344 | <0,0001 |
| Brent | -0,0131 | 0,0069 | 0,0639 |
| Inflação dos EUA | 0,0554 | 0,0962 | 0,5682 |
| Índice agrícola | 0,0829 | 0,0175 | <0,0001 |

O modelo apresentou:

- $N=56$;
- $R^2=0{,}9320$;
- $R^2$ ajustado de `0,9204`;
- AIC de `123,44`;
- BIC de `141,67`.

**[INSERIR GRÁFICO 2 AQUI — IPCA observado e ajustado]**

![IPCA observado e ajustado](outputs/external_supply_shocks/graficos/03_ipca_observado_ajustado.png)

*Figura 2 — Inflação brasileira observada e valores ajustados pelo modelo completo
com hiato do produto. Fonte: elaboração própria.*

O gráfico permite avaliar em quais períodos o modelo acompanha a dinâmica da
inflação e em quais episódios permanecem erros de previsão relevantes. A
proximidade visual entre as séries deve ser analisada em conjunto com os testes dos
resíduos, e não apenas com o elevado coeficiente de determinação.

**[INSERIR GRÁFICO 3 AQUI — Coeficientes e intervalos HAC]**

![Coeficientes e intervalos HAC](outputs/external_supply_shocks/graficos/04_coeficientes_hac.png)

*Figura 3 — Coeficientes do modelo completo com produto e intervalos de confiança
HAC de 95%. Intervalos que cruzam zero indicam que não se rejeita a hipótese de
coeficiente nulo a 5%. Fonte: elaboração própria.*

### Modelo completo com hiato do desemprego

| Variável | Coeficiente | Valor-p HAC |
|---|---:|---:|
| Inflação defasada | 0,4261 | <0,0001 |
| Expectativa defasada | 0,8008 | <0,0001 |
| Hiato do desemprego | -0,0504 | 0,6274 |
| Depreciação cambial | 0,0062 | 0,4096 |
| Preços administrados | 0,1719 | <0,0001 |
| Brent | -0,0105 | 0,1657 |
| Inflação dos EUA | 0,0855 | 0,3613 |
| Índice agrícola | 0,0813 | 0,0003 |

Nesse modelo, o hiato do desemprego passa a apresentar o sinal negativo previsto
pela teoria, mas continua estatisticamente não significativo.

## 7. O resultado mais consistente: commodities agrícolas

O coeficiente do índice agrícola foi positivo e significativo nas quatro
especificações de oferta:

| Especificação | Coeficiente | Valor-p HAC |
|---|---:|---:|
| Externa com produto | 0,0906 | 0,0003 |
| Externa com desemprego | 0,1002 | 0,0009 |
| Completa com produto | 0,0829 | <0,0001 |
| Completa com desemprego | 0,0813 | 0,0003 |

No modelo completo com produto, uma elevação de 1 ponto percentual na variação
anual do índice agrícola está associada a aproximadamente `0,083` ponto percentual
adicional de inflação brasileira em 12 meses, mantidas as demais variáveis
constantes.

**[INSERIR GRÁFICO 4 AQUI — Relação parcial do índice agrícola]**

![Relação parcial entre índice agrícola e IPCA](outputs/external_supply_shocks/graficos/05_relacao_parcial_indice_agricola.png)

*Figura 4 — Relação parcial entre a variação do índice agrícola e o IPCA. Os eixos
mostram os resíduos obtidos após retirar o efeito dos demais regressores do modelo
completo. A reta possui inclinação igual ao coeficiente parcial estimado para o
índice agrícola. Fonte: elaboração própria.*

Essa associação é compatível com canais de transmissão envolvendo alimentos,
insumos agroindustriais, bens comercializáveis, exportações e expectativas. Ainda
assim, ela não estabelece causalidade.

Brent não foi significativo a 5%. A inflação americana apresentou sinal negativo
e significância em uma especificação mais restrita, mas mudou de sinal e perdeu
significância nos modelos completos. Portanto, esses dois resultados não são
robustos.

## 8. Diagnósticos do modelo de oferta

| Modelo | Durbin–Watson | BG p | BP p | RESET p |
|---|---:|---:|---:|---:|
| Externo — produto | 1,6608 | 0,0002 | 0,0162 | 0,0964 |
| Externo — desemprego | 1,5869 | 0,0004 | 0,0143 | 0,1916 |
| Completo — produto | 1,9128 | 0,0014 | 0,1350 | 0,1738 |
| Completo — desemprego | 1,6997 | 0,0020 | 0,2739 | 0,4832 |

O modelo completo com produto apresenta Durbin–Watson próximo de 2 e não rejeita
homocedasticidade ou forma funcional linear nos testes de Breusch–Pagan e RESET.
Mesmo assim, Breusch–Godfrey continua detectando autocorrelação de até quarta
ordem. Os erros HAC são mantidos, mas uma especificação dinâmica adicional ainda
deve ser investigada.

Os maiores VIF estão entre `5` e `6,5`, principalmente para inflação passada e
expectativas. Isso indica multicolinearidade moderada, coerente com a proximidade
conceitual dessas variáveis, mas não extrema.

## 9. Principais conclusões preliminares

Os resultados sugerem que a inflação brasileira no período analisado combina:

1. **persistência**, observada no efeito da inflação defasada;
2. **componente expectacional**, especialmente nos modelos completos;
3. **preços administrados**, positivos e significativos;
4. **condições cíclicas**, com evidência mais favorável ao hiato do produto;
5. **choques agrícolas internacionais**, o resultado externo mais estável.

A evidência para o hiato do desemprego permanece fraca. Isso pode refletir
informalidade, mudanças na participação, limitações na mensuração da ociosidade e
alterações estruturais do mercado de trabalho brasileiro.

Não seria correto concluir, com esta etapa, que a Curva de Phillips foi confirmada
ou rejeitada definitivamente. A amostra é curta, contém a recessão de 2014–2016,
a pandemia e o choque inflacionário de 2021–2022. Os hiatos são não observáveis e
dependem do método de extração de tendência.

## 10. Próximos passos

As próximas etapas da pesquisa incluem:

- testar estruturas adicionais de defasagens;
- avaliar possíveis quebras estruturais;
- comparar medidas alternativas de produto potencial e desemprego estrutural;
- examinar subamostras, respeitando o pequeno número de observações;
- investigar o repasse cambial e de commodities com defasagens;
- verificar especificações com inflação de preços livres.

Mais do que encontrar uma única equação definitiva, o exercício mostra que a
dinâmica inflacionária brasileira exige a combinação entre teoria, cuidado com a
construção dos dados e testes de robustez.

---

**Fontes:** IBGE, Banco Central do Brasil, Banco Mundial e U.S. Bureau of Labor
Statistics/FRED.

**Orientação:** Prof. Dr. Eduardo Kiyoshi Tonooka.

#Economia #Macroeconomia #Inflação #CurvaDePhillips #Econometria
#PolíticaMonetária #PesquisaEconômica #Commodities
