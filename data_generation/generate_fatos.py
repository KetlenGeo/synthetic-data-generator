import numpy as np
import pandas as pd

import config as cfg


def generate_contracts(customers, companies, rng):
    start, end = pd.Timestamp(cfg.START_DATE), pd.Timestamp(cfg.END_DATE)
    start_dates = pd.to_datetime(rng.choice(pd.date_range(start, end), cfg.N_CONTRACTS))
    end_dates = start_dates + pd.to_timedelta(rng.integers(180, 900, cfg.N_CONTRACTS), unit='D')
    return pd.DataFrame({'IdContrato': range(1, cfg.N_CONTRACTS + 1),
                         'IdCliente': rng.choice(customers.IdCliente, cfg.N_CONTRACTS),
                         'IdEmpresa': rng.choice(companies.IdEmpresa, cfg.N_CONTRACTS),
                         'InicioContrato': start_dates, 'FimContrato': end_dates,
                         'StatusContrato': np.where(end_dates >= end, 'Ativo', 'Encerrado')})


def generate_allocations(contracts, assets, rng):
    # Alocações fixas evitam contracts sobrepostos para o mesmo bem.
    if len(assets) < len(contracts):
        raise ValueError('É necessário pelo menos um bem por contrato.')
    ids = rng.permutation(contracts.IdContrato.to_numpy())
    allocated_assets = rng.permutation(assets.IdBem.to_numpy())[:3 * len(ids)]
    return pd.DataFrame({'IdContrato': np.resize(ids, len(allocated_assets)), 'IdBem': allocated_assets})


def generate_daily_availability(contracts, allocations, rng):
    start, end = pd.Timestamp(cfg.START_DATE), pd.Timestamp(cfg.END_DATE)
    frames = []
    for row in allocations.merge(contracts, on='IdContrato').itertuples(index=False):
        dates = pd.date_range(max(start, row.InicioContrato), min(end, row.FimContrato))
        maintenance = (rng.random(len(dates)) < cfg.MAINTENANCE_PROBABILITY).astype('int8')
        frames.append(pd.DataFrame({'Data': dates, 'IdContrato': row.IdContrato,
                                    'IdBem': row.IdBem, 'Ocupado': 1 - maintenance,
                                    'ParadoManutencao': maintenance}))
    return pd.concat(frames, ignore_index=True)


def generate_monthly_finance(contracts, rng):
    start, end = pd.Timestamp(cfg.START_DATE), pd.Timestamp(cfg.END_DATE)
    frames = []
    for row in contracts.itertuples(index=False):
        months = pd.period_range(max(start, row.InicioContrato), min(end, row.FimContrato), freq='M')
        n = len(months)
        frames.append(pd.DataFrame({'DataMes': months.to_timestamp(), 'AnoMes': months.strftime('%Y%m'),
                                    'IdContrato': row.IdContrato,
                                    'Receita': np.maximum(0, rng.normal(cfg.MEAN_REVENUE, cfg.REVENUE_STD, n)).round(2),
                                    'Meta': cfg.MEAN_REVENUE,
                                    'Multas': rng.uniform(0, 5000, n).round(2),
                                    'NotasDebito': rng.uniform(0, 3000, n).round(2),
                                    'Pendencias': rng.uniform(0, 7000, n).round(2)}))
    return pd.concat(frames, ignore_index=True)
