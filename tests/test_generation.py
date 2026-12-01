import pandas as pd
import pytest

import config as cfg
from main import generate, export


@pytest.fixture(scope='module')
def tables():
    return generate()


def test_reproducibility(tables):
    for name, frame in generate().items():
        pd.testing.assert_frame_equal(tables[name], frame)


def test_dimensions(tables):
    for name, key, count in [('dEmpresa','IdEmpresa',cfg.N_COMPANIES), ('dCliente','IdCliente',cfg.N_CUSTOMERS), ('dBem','IdBem',cfg.N_ASSETS), ('dContrato','IdContrato',cfg.N_CONTRACTS)]:
        assert len(tables[name]) == count
        assert tables[name][key].is_unique
        assert tables[name][key].notna().all()
    c = tables['dContrato']
    assert c.IdCliente.isin(tables['dCliente'].IdCliente).all()
    assert c.IdEmpresa.isin(tables['dEmpresa'].IdEmpresa).all()
    assert (c.StatusContrato.eq('Ativo') == c.FimContrato.ge(pd.Timestamp(cfg.END_DATE))).all()


def test_daily_fact(tables):
    f = tables['fDisponibilidadeDiaria']
    assert not f.duplicated(['Data','IdBem']).any()
    assert f.Data.isin(tables['dCalendario'].Data).all()
    assert f.IdBem.isin(tables['dBem'].IdBem).all()
    assert f.IdContrato.isin(tables['dContrato'].IdContrato).all()
    assert f[['Ocupado','ParadoManutencao']].isin([0,1]).all().all()
    assert (f.Ocupado + f.ParadoManutencao).eq(1).all()
    assert abs(f.ParadoManutencao.mean() - cfg.MAINTENANCE_PROBABILITY) < 0.02
    joined = f.merge(tables['dContrato'], on='IdContrato')
    assert joined.Data.between(joined.InicioContrato, joined.FimContrato).all()
    assert len(f.merge(tables['bContratoBem'], on=['IdContrato','IdBem'])) == len(f)
    assert tables['bContratoBem'].IdBem.is_unique


def test_monthly_fact(tables):
    f = tables['fFinanceiroMensal']
    assert not f.duplicated(['AnoMes','IdContrato']).any()
    assert f.DataMes.isin(tables['dCalendario'].Data).all()
    assert f.IdContrato.isin(tables['dContrato'].IdContrato).all()
    assert f[['Receita','Meta','Multas','NotasDebito','Pendencias']].ge(0).all().all()
    joined = f.merge(tables['dContrato'], on='IdContrato')
    assert joined.DataMes.dt.to_period('M').between(joined.InicioContrato.dt.to_period('M'), joined.FimContrato.dt.to_period('M')).all()


def test_export(tmp_path, tables):
    export({'dEmpresa': tables['dEmpresa']}, tmp_path, excel=True)
    assert (tmp_path / 'dEmpresa.csv').exists()
    assert (tmp_path / 'dados_sinteticos.xlsx').exists()
