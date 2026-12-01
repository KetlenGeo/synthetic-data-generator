import numpy as np
import pandas as pd

import config as cfg


def generate_calendar():
    df = pd.DataFrame({'Data': pd.date_range(cfg.START_DATE, cfg.END_DATE)})
    return df.assign(Ano=df.Data.dt.year, Mes=df.Data.dt.month,
                     AnoMes=df.Data.dt.strftime('%Y%m'), MesNome=df.Data.dt.month_name(),
                     DiaSemana=df.Data.dt.weekday + 1)


def generate_companies(rng: np.random.Generator):
    return pd.DataFrame({'IdEmpresa': range(1, cfg.N_COMPANIES + 1),
                         'Empresa': [f'Empresa {i}' for i in range(1, cfg.N_COMPANIES + 1)],
                         'Matriz': rng.choice(['BH', 'SP', 'RJ'], cfg.N_COMPANIES)})


def generate_customers(rng: np.random.Generator):
    return pd.DataFrame({'IdCliente': range(1, cfg.N_CUSTOMERS + 1),
                         'Cliente': [f'Cliente {i}' for i in range(1, cfg.N_CUSTOMERS + 1)],
                         'Segmento': rng.choice(['Corporativo', 'Publico', 'Privado'], cfg.N_CUSTOMERS)})


def generate_assets(rng: np.random.Generator):
    start = pd.Timestamp(cfg.START_DATE)
    return pd.DataFrame({'IdBem': range(1, cfg.N_ASSETS + 1),
                         'TipoBem': rng.choice(['Veiculo Leve', 'Veiculo Pesado'], cfg.N_ASSETS),
                         'DataAquisicao': rng.choice(pd.date_range(start - pd.DateOffset(years=7), start - pd.Timedelta(days=1)), cfg.N_ASSETS)})
