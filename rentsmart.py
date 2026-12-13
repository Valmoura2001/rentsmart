#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RentSmart — Sistema de Orçamento de Locação
R.M Imóveis

Aplicação em Python com Programação Orientada a Objetos que recebe as
características da locação, aplica as regras comerciais da imobiliária,
calcula o orçamento mensal e gera um arquivo CSV com a projeção dos
12 meses do contrato.

Disciplina: Algorithmic Thinking & Introduction to Object-Oriented Programming
Aluna: Valeria Carvalho
"""

import csv


# ---------------------------------------------------------------------------
# Classes dos imóveis
# ---------------------------------------------------------------------------
# A classe Imovel guarda o que todos os imóveis têm em comum (o aluguel-base
# e a forma de montar o detalhamento). Cada categoria (Apartamento, Casa e
# Estudio) herda de Imovel e aplica as suas próprias regras de adicional.
# Assim, se a imobiliária mudar uma regra, a alteração é feita em um lugar só.


class Imovel:
    """Classe base de todos os imóveis da R.M Imóveis."""

    def __init__(self, categoria, aluguel_base):
        self.categoria = categoria          # nome da categoria do imóvel
        self.aluguel_base = aluguel_base    # valor do aluguel de 1 quarto

    def calcular_adicionais(self):
        """Retorna a lista de adicionais (descricao, valor)."""
        return []

    def calcular_desconto(self, valor_com_adicionais):
        """Retorna o desconto sobre o aluguel. Por padrão, não há desconto."""
        return 0.0

    def valor_mensal(self):
        """Calcula o aluguel mensal final: base + adicionais - desconto."""
        adicionais = sum(valor for _, valor in self.calcular_adicionais())
        subtotal = self.aluguel_base + adicionais
        desconto = self.calcular_desconto(subtotal)
        return subtotal - desconto

    def detalhamento(self):
        """Monta as linhas do resumo, para o cliente entender o valor final."""
        linhas = [(f"Aluguel-base ({self.categoria})", self.aluguel_base)]
        linhas.extend(self.calcular_adicionais())

        adicionais = sum(valor for _, valor in self.calcular_adicionais())
        subtotal = self.aluguel_base + adicionais
        desconto = self.calcular_desconto(subtotal)
        if desconto > 0:
            linhas.append(("Desconto de 5% (sem crianças)", -desconto))
        return linhas


class Apartamento(Imovel):
    """Apartamento: base de R$ 700,00 (1 quarto).

    Regras próprias:
    - 2 quartos: adicional de R$ 200,00;
    - vaga de garagem: adicional de R$ 300,00;
    - cliente sem crianças: 5% de desconto sobre o aluguel,
      calculado depois dos adicionais.
    """

    ALUGUEL_BASE = 700.00
    ADICIONAL_SEGUNDO_QUARTO = 200.00
    ADICIONAL_GARAGEM = 300.00
    PERCENTUAL_DESCONTO = 0.05

    def __init__(self, quartos, vaga_garagem, tem_criancas):
        super().__init__("Apartamento", self.ALUGUEL_BASE)
        self.quartos = quartos              # 1 ou 2 quartos
        self.vaga_garagem = vaga_garagem    # True se quiser vaga
        self.tem_criancas = tem_criancas    # True se tiver crianças

    def calcular_adicionais(self):
        adicionais = []
        if self.quartos == 2:
            adicionais.append(("Adicional de 2º quarto", self.ADICIONAL_SEGUNDO_QUARTO))
        if self.vaga_garagem:
            adicionais.append(("Vaga de garagem", self.ADICIONAL_GARAGEM))
        return adicionais

    def calcular_desconto(self, valor_com_adicionais):
        # O desconto só vale para apartamento e para quem não tem crianças.
        if not self.tem_criancas:
            return valor_com_adicionais * self.PERCENTUAL_DESCONTO
        return 0.0


class Casa(Imovel):
    """Casa: base de R$ 900,00 (1 quarto).

    Regras próprias:
    - 2 quartos: adicional de R$ 250,00;
    - vaga de garagem: adicional de R$ 300,00.
    """

    ALUGUEL_BASE = 900.00
    ADICIONAL_SEGUNDO_QUARTO = 250.00
    ADICIONAL_GARAGEM = 300.00

    def __init__(self, quartos, vaga_garagem):
        super().__init__("Casa", self.ALUGUEL_BASE)
        self.quartos = quartos
        self.vaga_garagem = vaga_garagem

    def calcular_adicionais(self):
        adicionais = []
        if self.quartos == 2:
            adicionais.append(("Adicional de 2º quarto", self.ADICIONAL_SEGUNDO_QUARTO))
        if self.vaga_garagem:
            adicionais.append(("Vaga de garagem", self.ADICIONAL_GARAGEM))
        return adicionais


class Estudio(Imovel):
    """Estúdio: base de R$ 1.200,00.

    Regra de estacionamento própria:
    - pacote inicial de 2 vagas: R$ 250,00;
    - cada vaga adicional: R$ 60,00.
    """

    ALUGUEL_BASE = 1200.00
    PACOTE_DUAS_VAGAS = 250.00
    VALOR_VAGA_ADICIONAL = 60.00

    def __init__(self, vagas_estacionamento):
        super().__init__("Estúdio", self.ALUGUEL_BASE)
        self.vagas_estacionamento = vagas_estacionamento  # total de vagas

    def calcular_adicionais(self):
        if self.vagas_estacionamento == 0:
            return []
        adicionais = [("Pacote de estacionamento (2 vagas)", self.PACOTE_DUAS_VAGAS)]
        vagas_extras = self.vagas_estacionamento - 2
        if vagas_extras > 0:
            valor_extras = vagas_extras * self.VALOR_VAGA_ADICIONAL
            adicionais.append((f"Vagas adicionais ({vagas_extras} x R$ 60,00)", valor_extras))
        return adicionais


# ---------------------------------------------------------------------------
# Classe do orçamento
# ---------------------------------------------------------------------------


class Orcamento:
    """Junta o imóvel escolhido com a taxa contratual.

    A taxa contratual (R$ 2.000,00) é separada do aluguel mensal e pode
    ser parcelada em até 5 vezes. Esta classe monta o resumo na tela e
    gera a projeção dos 12 meses em arquivo CSV.
    """

    TAXA_CONTRATUAL = 2000.00
    MAXIMO_PARCELAS = 5
    MESES_CONTRATO = 12

    def __init__(self, imovel, parcelas_taxa):
        self.imovel = imovel
        self.parcelas_taxa = parcelas_taxa

    @property
    def valor_parcela_taxa(self):
        """Valor de cada parcela da taxa contratual."""
        return self.TAXA_CONTRATUAL / self.parcelas_taxa

    def projecao_12_meses(self):
        """Retorna a lista dos 12 meses: (mes, aluguel, parcela_taxa, total)."""
        aluguel = self.imovel.valor_mensal()
        projecao = []
        for mes in range(1, self.MESES_CONTRATO + 1):
            # A parcela da taxa só aparece nos meses do parcelamento.
            parcela = self.valor_parcela_taxa if mes <= self.parcelas_taxa else 0.0
            projecao.append((mes, aluguel, parcela, aluguel + parcela))
        return projecao

    def exibir_resumo(self):
        """Mostra o orçamento detalhado no terminal."""
        print()
        print("=" * 56)
        print("RESUMO DO ORÇAMENTO — R.M IMÓVEIS")
        print("=" * 56)
        for descricao, valor in self.imovel.detalhamento():
            print(f"{descricao:<42} R$ {valor:>9.2f}")
        print("-" * 56)
        print(f"{'ALUGUEL MENSAL':<42} R$ {self.imovel.valor_mensal():>9.2f}")
        print()
        print("Taxa contratual (cobrada à parte do aluguel):")
        print(f"  Valor total: R$ {self.TAXA_CONTRATUAL:.2f}")
        print(f"  Parcelamento: {self.parcelas_taxa}x de R$ {self.valor_parcela_taxa:.2f}")
        print()
        primeiro_mes = self.imovel.valor_mensal() + self.valor_parcela_taxa
        print(f"Total do 1º mês (aluguel + parcela da taxa): R$ {primeiro_mes:.2f}")
        print("=" * 56)

    def gerar_csv(self, nome_arquivo="projecao_12_meses.csv"):
        """Gera o CSV com a projeção dos 12 meses da locação."""
        with open(nome_arquivo, "w", newline="", encoding="utf-8") as arquivo:
            escritor = csv.writer(arquivo, delimiter=";")
            escritor.writerow(["Mes", "Aluguel (R$)", "Parcela taxa contratual (R$)", "Total do mes (R$)"])
            for mes, aluguel, parcela, total in self.projecao_12_meses():
                escritor.writerow([
                    mes,
                    f"{aluguel:.2f}".replace(".", ","),
                    f"{parcela:.2f}".replace(".", ","),
                    f"{total:.2f}".replace(".", ","),
                ])
        return nome_arquivo


# ---------------------------------------------------------------------------
# Leitura e validação das entradas do usuário
# ---------------------------------------------------------------------------
# Cada pergunta repete até o usuário digitar uma resposta válida.
# Isso evita que o programa quebre com uma digitação errada.


def ler_opcao(pergunta, opcoes_validas):
    """Lê uma opção do menu e só aceita valores da lista de opções válidas."""
    while True:
        resposta = input(pergunta).strip()
        if resposta in opcoes_validas:
            return resposta
        print(f"Opção inválida. Digite uma destas opções: {', '.join(opcoes_validas)}.")


def ler_sim_ou_nao(pergunta):
    """Lê uma resposta sim/não e retorna True para sim e False para não."""
    while True:
        resposta = input(pergunta).strip().lower()
        if resposta in ("s", "sim"):
            return True
        if resposta in ("n", "nao", "não"):
            return False
        print("Resposta inválida. Digite 's' para sim ou 'n' para não.")


def ler_inteiro(pergunta, minimo, maximo):
    """Lê um número inteiro dentro do intervalo permitido."""
    while True:
        resposta = input(pergunta).strip()
        try:
            numero = int(resposta)
        except ValueError:
            print("Digite um número inteiro válido.")
            continue
        if minimo <= numero <= maximo:
            return numero
        print(f"O valor deve estar entre {minimo} e {maximo}.")


# ---------------------------------------------------------------------------
# Fluxo principal do programa
# ---------------------------------------------------------------------------


def montar_imovel():
    """Pergunta a categoria e as características e cria o objeto do imóvel."""
    print()
    print("Qual é a categoria do imóvel?")
    print("  1 - Apartamento (aluguel-base de R$ 700,00)")
    print("  2 - Casa        (aluguel-base de R$ 900,00)")
    print("  3 - Estúdio     (aluguel-base de R$ 1.200,00)")
    categoria = ler_opcao("Digite o número da categoria: ", ["1", "2", "3"])

    if categoria == "1":
        quartos = ler_inteiro("Quantos quartos? (1 ou 2): ", 1, 2)
        garagem = ler_sim_ou_nao("Deseja vaga de garagem por R$ 300,00? (s/n): ")
        criancas = ler_sim_ou_nao("O cliente possui crianças? (s/n): ")
        return Apartamento(quartos, garagem, criancas)

    if categoria == "2":
        quartos = ler_inteiro("Quantos quartos? (1 ou 2): ", 1, 2)
        garagem = ler_sim_ou_nao("Deseja vaga de garagem por R$ 300,00? (s/n): ")
        return Casa(quartos, garagem)

    # Estúdio: o estacionamento é contratado em pacote de 2 vagas,
    # com vagas adicionais avulsas.
    quer_estacionamento = ler_sim_ou_nao(
        "Deseja o pacote de estacionamento com 2 vagas por R$ 250,00? (s/n): "
    )
    if not quer_estacionamento:
        return Estudio(0)
    vagas_extras = ler_inteiro(
        "Quantas vagas adicionais além das 2 do pacote? (0 a 10, R$ 60,00 cada): ", 0, 10
    )
    return Estudio(2 + vagas_extras)


def main():
    print("=" * 56)
    print("RentSmart — Sistema de Orçamento de Locação")
    print("R.M Imóveis")
    print("=" * 56)

    continuar = True
    while continuar:
        imovel = montar_imovel()

        parcelas = ler_inteiro(
            "Em quantas parcelas deseja pagar a taxa contratual de "
            "R$ 2.000,00? (1 a 5): ",
            1,
            Orcamento.MAXIMO_PARCELAS,
        )

        orcamento = Orcamento(imovel, parcelas)
        orcamento.exibir_resumo()

        nome_arquivo = orcamento.gerar_csv()
        print(f"Arquivo '{nome_arquivo}' gerado com a projeção dos 12 meses.")

        continuar = ler_sim_ou_nao("\nDeseja fazer outro orçamento? (s/n): ")

    print("\nObrigado por usar o RentSmart!")


if __name__ == "__main__":
    main()
