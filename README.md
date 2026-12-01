# Synthetic Data Generator — Gestão de Frotas

Pipeline em Python para geração reproduzível de dados sintéticos operacionais e financeiros de gestão de frotas. O projeto produz tabelas dimensionais e fatos com chaves consistentes, granularidade explícita e regras de negócio configuráveis, sem utilizar dados reais de clientes.

## Tecnologias

Python, NumPy, Pandas, OpenPyXL, Pytest e GitHub Actions.

## Arquitetura

```mermaid
flowchart LR
    A[Configuração e seed] --> B[Geração de dimensões]
    B --> C[Contratos e alocação de bens]
    C --> D[Fato operacional diário]
    C --> E[Fato financeiro mensal]
    B --> F[Exportação CSV e Excel]
    C --> F
    D --> F
    E --> F
    F --> G[BI e análise de dados]
```

## Modelagem de dados

| Tabela | Granularidade / chave | Quantidade padrão (seed 42) |
|---|---|---:|
| dCalendario | Data | 1.096 |
| dEmpresa | Identificador da empresa | 5 |
| dCliente | Identificador do cliente | 120 |
| dBem | Identificador do bem | 600 |
| dContrato | Identificador do contrato | 350 |
| bContratoBem | Alocação contrato–bem (bem único) | 600 |
| fDisponibilidadeDiaria | Data e bem | Variável |
| fFinanceiroMensal | Mês e contrato | Variável |

```mermaid
erDiagram
    dEmpresa ||--o{ dContrato : empresa
    dCliente ||--o{ dContrato : cliente
    dContrato ||--o{ bContratoBem : alocacao
    dBem ||--o| bContratoBem : bem
    dContrato ||--o{ fDisponibilidadeDiaria : contrato
    dBem ||--o{ fDisponibilidadeDiaria : bem
    dCalendario ||--o{ fDisponibilidadeDiaria : data
    dContrato ||--o{ fFinanceiroMensal : contrato
    dCalendario ||--o{ fFinanceiroMensal : inicio_mes
```

Para consumo em BI, relacione `dCalendario.Data` à coluna `Data` do fato diário e à coluna `DataMes` do fato mensal. As medidas financeiras representam o mês inteiro. Os atributos de empresa e cliente são acessíveis por meio dos contratos; evite caminhos de filtragem redundantes pela tabela de alocação.

## Regras de negócio e premissas

- Janela de observação: janeiro de 2022 a dezembro de 2024, inclusive.
- Cada contrato começa dentro da janela e dura entre 180 e 899 dias. O status é avaliado no encerramento da janela, considerando a data final inclusiva.
- Cada contrato recebe de um a três bens, conforme a capacidade da frota. Cada bem pertence a no máximo um contrato durante toda a simulação, sem realocação.
- O fato diário abrange bens alocados durante a vigência dos contratos. A manutenção é simulada com probabilidade de 8%; os indicadores de ocupação e manutenção são mutuamente exclusivos. Dias ociosos sem alocação não são considerados.
- O fato financeiro inclui os meses que se sobrepõem à vigência do contrato e à janela de observação. A receita é simulada em torno da média configurada, sem valores negativos. Meses parciais não são rateados; os demais valores são simulados independentemente e não representam saldos contábeis.
- A reprodução dos resultados pressupõe a mesma seed, configuração e versões das dependências.

## Execução local (opcional)

Ambiente de referência: Python 3.12.

```bash
python -m venv .venv
```

Ative o ambiente virtual: no Windows (PowerShell), ` .\.venv\Scripts\Activate.ps1`; no Linux/macOS, `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python main.py
python main.py --excel --output output --seed 42
```

A execução padrão gera arquivos CSV. A opção `--excel` também gera uma planilha Excel. Os dados gerados são excluídos do controle de versão. A configuração está centralizada em `config.py`.

## Testes e qualidade

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Os testes verificam reprodutibilidade, chaves dimensionais, integridade referencial, granularidade dos fatos, datas contratuais, distribuição da manutenção, valores financeiros não negativos e exportação CSV/Excel. O GitHub Actions está configurado para executar os testes em pushes e pull requests.

## Estrutura do projeto

```text
.
├── config.py
├── main.py
├── data_generation/
│   ├── generate_dimensoes.py
│   └── generate_fatos.py
├── tests/test_generation.py
├── .github/workflows/ci.yml
├── requirements.txt
└── requirements-dev.txt
```

## Escopo

Projeto demonstrativo de geração de dados sintéticos em ambiente local, não uma plataforma de produção. Não inclui relatório Power BI nem fatos de vendas, atendimento ou NPS. Todos os identificadores, entidades e valores financeiros gerados são fictícios. O foco é demonstrar Python, modelagem dimensional, integridade e reprodutibilidade de dados analíticos.

## Revisão de qualidade de código

A revisão funcional com Ruff e cobertura de testes foi concluída no [GitHub Actions](https://github.com/KetlenGeo/synthetic-data-generator/actions/runs/46547785658). Cobertura de linhas observada na revisão: 85%. A cobertura não comprova ausência de defeitos. A validação automática executa testes e análise estática em alterações de código; verificações de segurança podem ser acionadas manualmente em Actions. Os resultados históricos permanecem associados aos commits e ambientes originais.
