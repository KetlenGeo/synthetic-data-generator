import numpy as np
import pandas as pd

import config as cfg


def gerar_contratos(clientes, empresas, rng):
    start, end = pd.Timestamp(cfg.START_DATE), pd.Timestamp(cfg.END_DATE)
    inicio = pd.to_datetime(rng.choice(pd.date_range(start, end), cfg.N_CONTRATOS))
    fim = inicio + pd.to_timedelta(rng.integers(180, 900, cfg.N_CONTRATOS), unit='D')
    return pd.DataFrame({'IdContrato': range(1, cfg.N_CONTRATOS + 1),
                         'IdCliente': rng.choice(clientes.IdCliente, cfg.N_CONTRATOS),
                         'IdEmpresa': rng.choice(empresas.IdEmpresa, cfg.N_CONTRATOS),
                         'InicioContrato': inicio, 'FimContrato': fim,
                         'StatusContrato': np.where(fim >= end, 'Ativo', 'Encerrado')})


def gerar_alocacoes(contratos, bens, rng):
    # Alocações fixas evitam contratos sobrepostos para o mesmo bem.
    if len(bens) < len(contratos):
        raise ValueError('É necessário pelo menos um bem por contrato.')
    ids = rng.permutation(contratos.IdContrato.to_numpy())
    ativos = rng.permutation(bens.IdBem.to_numpy())[:3 * len(ids)]
    return pd.DataFrame({'IdContrato': np.resize(ids, len(ativos)), 'IdBem': ativos})


def gerar_disponibilidade_diaria(contratos, alocacoes, rng):
    start, end = pd.Timestamp(cfg.START_DATE), pd.Timestamp(cfg.END_DATE)
    frames = []
    for row in alocacoes.merge(contratos, on='IdContrato').itertuples(index=False):
        datas = pd.date_range(max(start, row.InicioContrato), min(end, row.FimContrato))
        parado = (rng.random(len(datas)) < cfg.PERC_INDISPONIBILIDADE).astype('int8')
        frames.append(pd.DataFrame({'Data': datas, 'IdContrato': row.IdContrato,
                                    'IdBem': row.IdBem, 'Ocupado': 1 - parado,
                                    'ParadoManutencao': parado}))
    return pd.concat(frames, ignore_index=True)


def gerar_financeiro_mensal(contratos, rng):
    start, end = pd.Timestamp(cfg.START_DATE), pd.Timestamp(cfg.END_DATE)
    frames = []
    for row in contratos.itertuples(index=False):
        meses = pd.period_range(max(start, row.InicioContrato), min(end, row.FimContrato), freq='M')
        n = len(meses)
        frames.append(pd.DataFrame({'DataMes': meses.to_timestamp(), 'AnoMes': meses.strftime('%Y%m'),
                                    'IdContrato': row.IdContrato,
                                    'Receita': np.maximum(0, rng.normal(cfg.FATURAMENTO_MEDIO, cfg.DESVIO_FATURAMENTO, n)).round(2),
                                    'Meta': cfg.FATURAMENTO_MEDIO,
                                    'Multas': rng.uniform(0, 5000, n).round(2),
                                    'NotasDebito': rng.uniform(0, 3000, n).round(2),
                                    'Pendencias': rng.uniform(0, 7000, n).round(2)}))
    return pd.concat(frames, ignore_index=True)
