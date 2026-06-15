# Insights sobre a dengue no Paraná

**Este projeto foi desenvolvido para a discilpina de Projeto em Business Intelligence e Analytics, do Curso Superior de Tecnologia em Banco de Dados da Pontifícia Universidade Católica do Rio Grande do Sul (PUCRS).**

![Mapa dos municípios do Paraná](https://github.com/v-bianchi/pucrs-projeto-bi-analytics/blob/main/screenshots/map.jpg)

## Instruções para rodar localmente

### Notebook

Você precisará de:
- Um ambiente Python 3.14.3 com Jupyter Notebooks instalado
- Dados brutos disponíveis para download [aqui](https://brpucrs-my.sharepoint.com/:u:/g/personal/victor_duarte002_edu_pucrs_br/IQAAj2Ss6kdsRrJ0mqpqqyswAVDX_ULgVjIR5eWfsqKxwRk?e=CThcmE) (aprox. 600MB)

Instruções:
1. clone o repositório localmente
2. crie uma pasta `data` na raiz do repositório
3. mova os dados brutos para a pasta `data`
4. execute o `notebook.ipynb`

### Dashboard

Abra o arquivo `Dengue.twbx` no Tableau.

## Fontes

Os dados abertos foram coletados das seguintes fontes:

- [Sinan/Dengue](https://dados.gov.br/dados/conjuntos-dados/arboviroses-dengue)
- [API Mosqlimate de dados meteorológicos](https://api.mosqlimate.org/docs/datastore/GET/climate-weekly/)
- [Atlas do Desenvolvimento Humano da ONU](https://basedosdados.org/dataset/cbfc7253-089b-44e2-8825-755e1419efc8?table=2b704f11-2b3a-485d-a492-71f86c7ea21a)
- [IBGE Divisão Territorial Brasileira](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/divisao-regional/23701-divisao-territorial-brasileira.html)
- [IBGE - área dos municípios](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/estrutura-territorial/15761-areas-dos-municipios.html)
- [IBGE - população dos municípios](https://www.ibge.gov.br/estatisticas/sociais/populacao.html)
- [IBGE - planilha de municípios limítrofes](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/estrutura-territorial/42224-municipios-limitrofes.html)