# RentSmart – Sistema de Orçamento de Locação (R.M Imóveis)

Aplicação em Python, orientada a objetos, que calcula o orçamento mensal de uma
locação, mostra a composição do valor e gera um arquivo CSV com a projeção dos
12 primeiros meses de contrato.

Projeto da disciplina *Algorithmic Thinking & Introduction to Object-Oriented Programming*.

## Requisitos

- Python 3.9 ou superior
- Nenhuma biblioteca externa (usa apenas a biblioteca padrão)

## Como executar

```bash
python rentsmart.py
```

O programa pergunta, nesta ordem:

1. Nome do cliente
2. Tipo de imóvel (1 – Apartamento, 2 – Casa, 3 – Estúdio)
3. Dados específicos do tipo escolhido:
   - **Apartamento:** quartos (1 ou 2), garagem (s/n), possui crianças (s/n)
   - **Casa:** quartos (1 ou 2), garagem (s/n)
   - **Estúdio:** quantidade de vagas de estacionamento (0 = nenhuma)
4. Número de parcelas da taxa contratual (1 a 5)

Entradas inválidas são recusadas e a pergunta é repetida.

Ao final, o sistema imprime o orçamento detalhado e grava o arquivo
`projecao_12_meses.csv` na pasta atual. Um exemplo já gerado está em
`orcamento_exemplo.csv`.

## Testes automatizados

```bash
python -m unittest -v
```

São 14 testes cobrindo as regras de cálculo, o parcelamento da taxa e a geração do CSV.

## Regras comerciais implementadas

| Item | Regra |
|---|---|
| Aluguel-base | Apartamento 1 quarto R$ 700,00 · Casa 1 quarto R$ 900,00 · Estúdio R$ 1.200,00 |
| 2º quarto | Apartamento +R$ 200,00 · Casa +R$ 250,00 |
| Garagem (casa/apartamento) | +R$ 300,00 por mês |
| Estúdio – estacionamento | Pacote de 2 vagas R$ 250,00 + R$ 60,00 por vaga adicional |
| Desconto | Apartamento sem crianças: 5% sobre o aluguel já com os adicionais |
| Taxa contratual | R$ 2.000,00, em até 5 parcelas, mostrada separadamente do aluguel |

### Premissas adotadas

- No estúdio, **0 vagas** significa sem estacionamento. Se o cliente pedir **1 vaga**, é cobrado
  o pacote inicial de 2 vagas (o sistema avisa). A partir de 3 vagas, cobra-se R$ 60,00 por vaga extra.
- O desconto de 5% incide sobre base + 2º quarto + garagem.
- Nas parcelas da taxa, a última absorve a diferença de centavos (ex.: 3x = 666,67 + 666,67 + 666,66).
- A taxa contratual é cobrada nos primeiros meses do contrato, uma parcela por mês.
- Valores monetários usam `Decimal`, evitando erros de arredondamento de `float`.

## Estrutura do projeto

```
RentSmart/
├── rentsmart.py          # código-fonte (classes + interface de console)
├── test_rentsmart.py     # testes automatizados
├── orcamento_exemplo.csv # exemplo de projeção gerada
└── README.md
```

## Estrutura de classes

| Classe | Responsabilidade |
|---|---|
| `ItemOrcamento` | Uma linha do orçamento (descrição + valor) |
| `Imovel` (abstrata) | Contrato comum: itens, desconto e cálculo do aluguel |
| `ImovelResidencial` | Regras compartilhadas por `Casa` e `Apartamento` (quartos e garagem) |
| `Apartamento`, `Casa`, `Estudio` | Regras específicas de cada categoria |
| `TaxaContratual` | Valor da taxa e parcelamento |
| `Orcamento` | Resumo, projeção de 12 meses e exportação do CSV |
| `Atendimento` | Entrada de dados e validação (interface de console) |

## Formato do CSV

Arquivo com separador `;` e vírgula decimal (abre direto no Excel em português).
Colunas: Mês, Aluguel, Parcela da taxa contratual, Total do mês, mais uma linha final
com o total dos 12 meses.

## Autor

Valéria de M. Fernandes Carvalho – 228657/Análise e Desenvolvimento de Sisitems
