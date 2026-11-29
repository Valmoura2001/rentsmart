"""Testes das regras comerciais. Execute: python -m unittest -v"""
import csv
import os
import tempfile
import unittest
from decimal import Decimal

from rentsmart import Apartamento, Casa, Estudio, Orcamento, TaxaContratual


class TestAluguel(unittest.TestCase):
    def test_apartamento_1_quarto_com_criancas(self):
        self.assertEqual(Apartamento(1, False, True).calcular_aluguel(), Decimal("700.00"))

    def test_apartamento_1_quarto_sem_criancas_tem_5_porcento(self):
        self.assertEqual(Apartamento(1, False, False).calcular_aluguel(), Decimal("665.00"))

    def test_apartamento_2_quartos_garagem_sem_criancas(self):
        # (700 + 200 + 300) = 1200; 5% de desconto = 60 -> 1140
        self.assertEqual(Apartamento(2, True, False).calcular_aluguel(), Decimal("1140.00"))

    def test_casa_1_quarto(self):
        self.assertEqual(Casa(1, False).calcular_aluguel(), Decimal("900.00"))

    def test_casa_2_quartos_com_garagem_nao_tem_desconto(self):
        self.assertEqual(Casa(2, True).calcular_aluguel(), Decimal("1450.00"))

    def test_estudio_sem_vagas(self):
        self.assertEqual(Estudio(0).calcular_aluguel(), Decimal("1200.00"))

    def test_estudio_pacote_de_2_vagas(self):
        self.assertEqual(Estudio(2).calcular_aluguel(), Decimal("1450.00"))

    def test_estudio_vagas_adicionais(self):
        # 1200 + 250 (pacote) + 2 x 60 = 1570
        self.assertEqual(Estudio(4).calcular_aluguel(), Decimal("1570.00"))

    def test_quartos_invalidos(self):
        with self.assertRaises(ValueError):
            Casa(3, False)


class TestTaxa(unittest.TestCase):
    def test_parcelas_somam_2000(self):
        for n in range(1, 6):
            self.assertEqual(sum(TaxaContratual().parcelar(n)), Decimal("2000.00"))

    def test_parcelamento_em_3_ajusta_centavos(self):
        self.assertEqual(TaxaContratual().parcelar(3),
                         [Decimal("666.67"), Decimal("666.67"), Decimal("666.66")])

    def test_parcelamento_invalido(self):
        for n in (0, 6):
            with self.assertRaises(ValueError):
                TaxaContratual().parcelar(n)


class TestOrcamentoECSV(unittest.TestCase):
    def test_projecao_12_meses_e_total(self):
        o = Orcamento("Cliente Teste", Casa(1, False), 5)
        projecao = o.projecao()
        self.assertEqual(len(projecao), 12)
        # aluguel 900 x 12 + taxa 2000 = 12.800
        self.assertEqual(o.total_primeiro_ano(), Decimal("12800.00"))
        self.assertEqual(projecao[4]["parcela_taxa"], Decimal("400.00"))
        self.assertEqual(projecao[5]["parcela_taxa"], Decimal("0.00"))

    def test_csv_gerado(self):
        o = Orcamento("Cliente Teste", Estudio(3), 2)
        with tempfile.TemporaryDirectory() as pasta:
            caminho = o.salvar_csv(os.path.join(pasta, "p.csv"))
            with open(caminho, encoding="utf-8-sig") as f:
                linhas = list(csv.reader(f, delimiter=";"))
        self.assertEqual(len(linhas), 14)  # cabeçalho + 12 meses + total


if __name__ == "__main__":
    unittest.main()
