"""
RentSmart - Sistema de Orçamento de Locação da R.M Imóveis
===========================================================

Aplicação em Python que recebe as características de uma locação, aplica
automaticamente as regras comerciais da imobiliária, calcula o orçamento
mensal e gera uma projeção de 12 meses em arquivo CSV.

Organização (Programação Orientada a Objetos):

    ItemOrcamento      -> uma linha do orçamento (descrição + valor)
    Imovel (abstrata)  -> contrato comum a todo imóvel
    ImovelResidencial  -> regras compartilhadas por Casa e Apartamento
    Apartamento, Casa, Estudio -> regras específicas de cada categoria
    TaxaContratual     -> taxa de R$ 2.000,00 e seu parcelamento
    Orcamento          -> junta imóvel + taxa, gera resumo e projeção
    Atendimento        -> interface de console (entrada e validação)

Execução:  python rentsmart.py
"""

import csv
from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

CENTAVOS = Decimal("0.01")


def dinheiro(valor) -> Decimal:
    """Converte para Decimal com 2 casas (evita erros de ponto flutuante)."""
    return Decimal(str(valor)).quantize(CENTAVOS, rounding=ROUND_HALF_UP)


def moeda(valor: Decimal) -> str:
    """Formata no padrão brasileiro: R$ 1.234,56"""
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


# ----------------------------------------------------------------------------
# Itens do orçamento
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class ItemOrcamento:
    """Uma linha do detalhamento do aluguel (positiva ou negativa)."""
    descricao: str
    valor: Decimal


# ----------------------------------------------------------------------------
# Imóveis
# ----------------------------------------------------------------------------
class Imovel(ABC):
    """Contrato comum: todo imóvel sabe listar seus itens e calcular o aluguel."""

    NOME = "Imóvel"
    ALUGUEL_BASE = Decimal("0")

    @abstractmethod
    def itens_aluguel(self) -> list:
        """Itens que compõem o aluguel ANTES de qualquer desconto."""

    def desconto(self, subtotal: Decimal):
        """Desconto aplicável (ItemOrcamento negativo) ou None. Padrão: nenhum."""
        return None

    def subtotal(self) -> Decimal:
        return sum((item.valor for item in self.itens_aluguel()), Decimal("0"))

    def detalhamento(self) -> list:
        """Lista completa: itens + desconto (se existir)."""
        itens = list(self.itens_aluguel())
        desc = self.desconto(self.subtotal())
        if desc is not None:
            itens.append(desc)
        return itens

    def calcular_aluguel(self) -> Decimal:
        """Aluguel mensal final = soma de todos os itens (já com desconto)."""
        return sum((item.valor for item in self.detalhamento()), Decimal("0"))

    def descricao(self) -> str:
        return self.NOME


class ImovelResidencial(Imovel):
    """Regras compartilhadas por Casa e Apartamento (evita repetição de código)."""

    ADICIONAL_2_QUARTOS = Decimal("0")
    ADICIONAL_GARAGEM = Decimal("300.00")

    def __init__(self, quartos: int, garagem: bool):
        if quartos not in (1, 2):
            raise ValueError("A quantidade de quartos deve ser 1 ou 2.")
        self.quartos = quartos
        self.garagem = garagem

    def itens_aluguel(self) -> list:
        itens = [ItemOrcamento(f"Aluguel-base ({self.NOME} de 1 quarto)", self.ALUGUEL_BASE)]
        if self.quartos == 2:
            itens.append(ItemOrcamento("Adicional de 2º quarto", self.ADICIONAL_2_QUARTOS))
        if self.garagem:
            itens.append(ItemOrcamento("Vaga de garagem", self.ADICIONAL_GARAGEM))
        return itens

    def descricao(self) -> str:
        garagem = "com garagem" if self.garagem else "sem garagem"
        return f"{self.NOME} de {self.quartos} quarto(s), {garagem}"


class Apartamento(ImovelResidencial):
    NOME = "Apartamento"
    ALUGUEL_BASE = Decimal("700.00")
    ADICIONAL_2_QUARTOS = Decimal("200.00")
    DESCONTO_SEM_CRIANCAS = Decimal("0.05")

    def __init__(self, quartos: int, garagem: bool, possui_criancas: bool):
        super().__init__(quartos, garagem)
        self.possui_criancas = possui_criancas

    def desconto(self, subtotal: Decimal):
        # 5% sobre o aluguel já com os adicionais, apenas para quem NÃO tem crianças
        if not self.possui_criancas:
            valor = dinheiro(subtotal * self.DESCONTO_SEM_CRIANCAS)
            return ItemOrcamento("Desconto de 5% (sem crianças)", -valor)
        return None

    def descricao(self) -> str:
        criancas = "com crianças" if self.possui_criancas else "sem crianças"
        return f"{super().descricao()}, {criancas}"


class Casa(ImovelResidencial):
    NOME = "Casa"
    ALUGUEL_BASE = Decimal("900.00")
    ADICIONAL_2_QUARTOS = Decimal("250.00")


class Estudio(Imovel):
    NOME = "Estúdio"
    ALUGUEL_BASE = Decimal("1200.00")
    PACOTE_INICIAL_VAGAS = 2
    PACOTE_INICIAL_VALOR = Decimal("250.00")
    VAGA_ADICIONAL = Decimal("60.00")

    def __init__(self, vagas: int):
        if vagas < 0:
            raise ValueError("A quantidade de vagas não pode ser negativa.")
        self.vagas = vagas

    def itens_aluguel(self) -> list:
        itens = [ItemOrcamento("Aluguel-base (Estúdio)", self.ALUGUEL_BASE)]
        if self.vagas > 0:
            itens.append(ItemOrcamento(
                f"Pacote inicial de estacionamento ({self.PACOTE_INICIAL_VAGAS} vagas)",
                self.PACOTE_INICIAL_VALOR))
            extras = max(0, self.vagas - self.PACOTE_INICIAL_VAGAS)
            if extras:
                itens.append(ItemOrcamento(
                    f"{extras} vaga(s) adicional(is) x {moeda(self.VAGA_ADICIONAL)}",
                    self.VAGA_ADICIONAL * extras))
        return itens

    def descricao(self) -> str:
        return f"Estúdio com {self.vagas} vaga(s) de estacionamento"


# ----------------------------------------------------------------------------
# Taxa contratual
# ----------------------------------------------------------------------------
class TaxaContratual:
    """Taxa única de R$ 2.000,00, parcelável em até 5 vezes."""

    VALOR = Decimal("2000.00")
    MAX_PARCELAS = 5

    def parcelar(self, quantidade: int) -> list:
        """Divide a taxa em parcelas; a última absorve eventuais centavos."""
        if not 1 <= quantidade <= self.MAX_PARCELAS:
            raise ValueError(f"O parcelamento deve ser de 1 a {self.MAX_PARCELAS} vezes.")
        base = (self.VALOR / quantidade).quantize(CENTAVOS, rounding=ROUND_HALF_UP)
        parcelas = [base] * quantidade
        parcelas[-1] = self.VALOR - base * (quantidade - 1)
        return parcelas


# ----------------------------------------------------------------------------
# Orçamento
# ----------------------------------------------------------------------------
class Orcamento:
    """Reúne imóvel + taxa contratual e produz resumo e projeção de 12 meses."""

    MESES = 12

    def __init__(self, cliente: str, imovel: Imovel, parcelas_taxa: int):
        self.cliente = cliente
        self.imovel = imovel
        self.taxa = TaxaContratual()
        self.parcelas_taxa = self.taxa.parcelar(parcelas_taxa)  # valida também

    def aluguel_mensal(self) -> Decimal:
        return self.imovel.calcular_aluguel()

    def resumo(self) -> str:
        linhas = ["=" * 62,
                  "  RENTSMART - ORÇAMENTO DE LOCAÇÃO | R.M IMÓVEIS",
                  "=" * 62,
                  f"Cliente : {self.cliente}",
                  f"Imóvel  : {self.imovel.descricao()}",
                  "-" * 62,
                  "COMPOSIÇÃO DO ALUGUEL MENSAL"]
        for item in self.imovel.detalhamento():
            valor = ("-" if item.valor < 0 else "") + moeda(abs(item.valor))
            linhas.append(f"  {item.descricao:<44} {valor:>14}")
        linhas += ["  " + "." * 58,
                   f"  {'ALUGUEL MENSAL':<44} {moeda(self.aluguel_mensal()):>14}",
                   "-" * 62,
                   "TAXA CONTRATUAL (cobrada à parte, não é aluguel)",
                   f"  Valor total da taxa{'':<26} {moeda(self.taxa.VALOR):>14}"]
        n = len(self.parcelas_taxa)
        if n == 1:
            linhas.append(f"  Condição: à vista{'':<28} {moeda(self.parcelas_taxa[0]):>14}")
        else:
            linhas.append(f"  Condição: {n}x (última parcela: {moeda(self.parcelas_taxa[-1])})")
            linhas.append(f"  Valor de cada parcela{'':<24} {moeda(self.parcelas_taxa[0]):>14}")
        linhas += ["-" * 62,
                   f"Total previsto no 1º ano: {moeda(self.total_primeiro_ano())}",
                   "=" * 62]
        return "\n".join(linhas)

    def projecao(self) -> list:
        """Projeção dos 12 primeiros meses (aluguel + parcela da taxa, se houver)."""
        aluguel = self.aluguel_mensal()
        linhas = []
        for mes in range(1, self.MESES + 1):
            parcela = self.parcelas_taxa[mes - 1] if mes <= len(self.parcelas_taxa) else Decimal("0.00")
            linhas.append({"mes": mes, "aluguel": aluguel,
                           "parcela_taxa": parcela, "total_mes": aluguel + parcela})
        return linhas

    def total_primeiro_ano(self) -> Decimal:
        return sum((linha["total_mes"] for linha in self.projecao()), Decimal("0"))

    def salvar_csv(self, caminho: str = "projecao_12_meses.csv") -> str:
        """Grava a projeção. Separador ';' e decimal ',' (abre direto no Excel BR)."""
        def fmt(v: Decimal) -> str:
            return f"{v:.2f}".replace(".", ",")

        with open(caminho, "w", newline="", encoding="utf-8-sig") as arquivo:
            escritor = csv.writer(arquivo, delimiter=";")
            escritor.writerow(["Mês", "Aluguel (R$)", "Parcela da taxa contratual (R$)", "Total do mês (R$)"])
            for linha in self.projecao():
                escritor.writerow([linha["mes"], fmt(linha["aluguel"]),
                                   fmt(linha["parcela_taxa"]), fmt(linha["total_mes"])])
            escritor.writerow(["TOTAL 12 MESES",
                               fmt(sum(l["aluguel"] for l in self.projecao())),
                               fmt(sum(l["parcela_taxa"] for l in self.projecao())),
                               fmt(self.total_primeiro_ano())])
        return caminho


# ----------------------------------------------------------------------------
# Interface de console
# ----------------------------------------------------------------------------
class Atendimento:
    """Cuida apenas da conversa com o usuário: pergunta, valida e monta o Orçamento."""

    @staticmethod
    def ler_texto(pergunta: str) -> str:
        while True:
            texto = input(pergunta).strip()
            if texto:
                return texto
            print("  -> Informe um valor, o campo não pode ficar vazio.")

    @staticmethod
    def ler_inteiro(pergunta: str, minimo: int, maximo: int) -> int:
        while True:
            entrada = input(pergunta).strip()
            if entrada.isdigit() and minimo <= int(entrada) <= maximo:
                return int(entrada)
            print(f"  -> Opção inválida. Digite um número de {minimo} a {maximo}.")

    @staticmethod
    def ler_sim_nao(pergunta: str) -> bool:
        while True:
            entrada = input(pergunta + " (s/n): ").strip().lower()
            if entrada in ("s", "sim"):
                return True
            if entrada in ("n", "nao", "não"):
                return False
            print("  -> Responda com 's' para sim ou 'n' para não.")

    def montar_imovel(self) -> Imovel:
        print("\nTipos de imóvel disponíveis:")
        print("  1 - Apartamento\n  2 - Casa\n  3 - Estúdio")
        tipo = self.ler_inteiro("Escolha o tipo (1-3): ", 1, 3)

        if tipo == 3:
            vagas = self.ler_inteiro("Quantas vagas de estacionamento (0 = nenhuma)? ", 0, 20)
            if vagas == 1:
                print("  Obs.: o estúdio possui pacote inicial de 2 vagas; será cobrado o pacote.")
            return Estudio(vagas)

        quartos = self.ler_inteiro("Quantidade de quartos (1 ou 2): ", 1, 2)
        garagem = self.ler_sim_nao("Deseja vaga de garagem?")
        if tipo == 1:
            criancas = self.ler_sim_nao("Possui crianças?")
            return Apartamento(quartos, garagem, criancas)
        return Casa(quartos, garagem)

    def executar(self) -> None:
        print("=" * 62)
        print("  RENTSMART - R.M IMÓVEIS | Orçamento de Locação")
        print("=" * 62)
        cliente = self.ler_texto("Nome do cliente: ")
        imovel = self.montar_imovel()
        parcelas = self.ler_inteiro("Parcelas da taxa contratual de R$ 2.000,00 (1 a 5): ", 1, 5)

        orcamento = Orcamento(cliente, imovel, parcelas)
        print("\n" + orcamento.resumo())

        caminho = orcamento.salvar_csv("projecao_12_meses.csv")
        print(f"\nProjeção dos 12 meses salva em: {caminho}")


def main() -> None:
    Atendimento().executar()


if __name__ == "__main__":
    main()
