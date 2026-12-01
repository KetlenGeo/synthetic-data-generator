import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import config as cfg
from data_generation.generate_dimensoes import generate_assets, generate_calendar, generate_customers, generate_companies
from data_generation.generate_fatos import (generate_allocations, generate_contracts,
                                            generate_daily_availability, generate_monthly_finance)


def generate(seed: int = cfg.SEED) -> dict[str, pd.DataFrame]:
    if pd.Timestamp(cfg.START_DATE) > pd.Timestamp(cfg.END_DATE):
        raise ValueError('START_DATE não pode ser posterior a END_DATE.')
    if min(cfg.N_ASSETS, cfg.N_COMPANIES, cfg.N_CUSTOMERS, cfg.N_CONTRACTS) <= 0:
        raise ValueError('As quantidades de entidades devem ser positivas.')
    if not 0 <= cfg.MAINTENANCE_PROBABILITY <= 1:
        raise ValueError('A probabilidade de manutenção deve estar entre zero e um.')
    rng = np.random.default_rng(seed)
    calendar = generate_calendar()
    companies, customers, assets = generate_companies(rng), generate_customers(rng), generate_assets(rng)
    contracts = generate_contracts(customers, companies, rng)
    allocations = generate_allocations(contracts, assets, rng)
    return {'dCalendario': calendar, 'dEmpresa': companies, 'dCliente': customers,
            'dBem': assets, 'dContrato': contracts, 'bContratoBem': allocations,
            'fDisponibilidadeDiaria': generate_daily_availability(contracts, allocations, rng),
            'fFinanceiroMensal': generate_monthly_finance(contracts, rng)}


def export(tables: dict[str, pd.DataFrame], output: Path, excel: bool = False) -> None:
    output.mkdir(parents=True, exist_ok=True)
    for name, frame in tables.items():
        frame.to_csv(output / f'{name}.csv', index=False, date_format='%Y-%m-%d')
    if excel:
        with pd.ExcelWriter(output / 'dados_sinteticos.xlsx', engine='openpyxl') as writer:
            for name, frame in tables.items():
                frame.to_excel(writer, sheet_name=name, index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description='Gera dados sintéticos para análise de frotas.')
    parser.add_argument('--output', type=Path, default=Path('output'))
    parser.add_argument('--seed', type=int, default=cfg.SEED)
    parser.add_argument('--excel', action='store_true', help='Exporta também uma planilha Excel.')
    args = parser.parse_args()
    tables = generate(args.seed)
    export(tables, args.output, args.excel)
    for name, frame in tables.items():
        print(f'{name}: {len(frame):,} registros')


if __name__ == '__main__':
    main()
