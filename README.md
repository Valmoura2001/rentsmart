# RentSmart — Sistema de Orçamento de Locação

Aplicação em Python, com Programação Orientada a Objetos, desenvolvida para a
imobiliária **R.M Imóveis**. O sistema recebe as características da locação,
aplica as regras comerciais da imobiliária, calcula o orçamento mensal,
apresenta um resumo detalhado e gera um arquivo CSV com a projeção dos
12 meses do contrato.

**Aluna:** Valeria Carvalho
**Disciplina:** Algorithmic Thinking & Introduction to Object-Oriented Programming

**Repositório no GitHub:** [COLAR AQUI O LINK DO REPOSITÓRIO]
**Vídeo pitch:** [COLAR AQUI O LINK DO VÍDEO]

## Como executar

Pré-requisito: Python 3 instalado (não usa nenhuma biblioteca externa).

1. Baixe ou clone este repositório.
2. Abra o terminal na pasta do projeto.
3. Execute:

```bash
python rentsmart.py
```

No Linux ou macOS, se necessário, use `python3 rentsmart.py`.

4. Responda às perguntas do menu:
   - categoria do imóvel (apartamento, casa ou estúdio);
   - quantidade de quartos e vaga de garagem, quando se aplicar;
   - se o cliente possui crianças (só para apartamento);
   - pacote de estacionamento e vagas adicionais (só para estúdio);
   - número de parcelas da taxa contratual (de 1 a 5).
5. Ao final, o programa mostra o resumo detalhado do orçamento e gera o
   arquivo `projecao_12_meses.csv` na mesma pasta, com mês, aluguel,
   parcela da taxa contratual e total de cada um dos 12 meses.
6. O programa pergunta se deseja fazer outro orçamento.

## Regras comerciais aplicadas

| Categoria | Aluguel-base | Adicionais |
| --- | --- | --- |
| Apartamento (1 quarto) | R$ 700,00 | 2º quarto: +R$ 200,00 · Garagem: +R$ 300,00 · Sem crianças: 5% de desconto após os adicionais |
| Casa (1 quarto) | R$ 900,00 | 2º quarto: +R$ 250,00 · Garagem: +R$ 300,00 |
| Estúdio | R$ 1.200,00 | Pacote de 2 vagas: +R$ 250,00 · Vaga adicional: +R$ 60,00 cada |

Além do aluguel, há uma **taxa contratual de R$ 2.000,00**, cobrada à parte
e parcelável em até 5 vezes. Na projeção de 12 meses, a parcela da taxa só
aparece nos meses do parcelamento escolhido.

## Estrutura do projeto

```
rentsmart.py                 código-fonte da aplicação
README.md                    este arquivo
projecao_12_meses.csv        arquivo gerado a cada orçamento
```

## Organização do código (orientação a objetos)

- **`Imovel`** — classe base com o aluguel-base, o cálculo do valor mensal
  e o detalhamento do orçamento.
- **`Apartamento`**, **`Casa`** e **`Estudio`** — herdam de `Imovel` e cada
  uma aplica as suas regras de adicional (e o desconto, no apartamento),
  usando polimorfismo nos métodos `calcular_adicionais()` e
  `calcular_desconto()`.
- **`Orcamento`** — junta o imóvel com a taxa contratual, monta o resumo
  na tela e gera o CSV com a projeção de 12 meses.
- Funções de leitura com validação (`ler_opcao`, `ler_sim_ou_nao`,
  `ler_inteiro`) repetem a pergunta até receber uma resposta válida.

## Exemplo de uso

Apartamento de 2 quartos, com garagem, cliente sem crianças, taxa em 5x:

- Aluguel-base: R$ 700,00
- Adicional de 2º quarto: R$ 200,00
- Vaga de garagem: R$ 300,00
- Desconto de 5% (sem crianças): −R$ 60,00
- **Aluguel mensal: R$ 1.140,00**
- Taxa contratual: 5x de R$ 400,00
- Total do 1º mês: R$ 1.540,00
