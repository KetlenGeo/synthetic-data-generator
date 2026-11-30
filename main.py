import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import config as cfg
from data_generation.generate_dimensoes import gerar_bem, gerar_calendario, gerar_cliente, gerar_empresa
from data_generation.generate_fatos import (gerar_alocacoes, gerar_contratos,
                                            gerar_disponibilidade_diaria, gerar_financeiro_mensal)


def generate(seed: int = cfg.SEED) -> dict[str, pd.DataFrame]:
    if pd.Timestamp(cfg.START_DATE) > pd.Timestamp(cfg.END_DATE):
        raise ValueError('START_DATE não pode ser posterior a END_DATE.')
    if min(cfg.N_BENS, cfg.N_EMPRESAS, cfg.N_CLIENTES, cfg.N_CONTRATOS) <= 0:
        raise ValueError('As quantidades de entidades devem ser positivas.')
    if not 0 <= cfg.PERC_INDISPONIBILIDADE <= 1:
        raise ValueError('A probabilidade de manutenção deve estar entre zero e um.')
    rng = np.random.default_rng(seed)
    calendario = gerar_calendario()
    empresas, clientes, bens = gerar_empresa(rng), gerar_cliente(rng), gerar_bem(rng)
    contratos = gerar_contratos(clientes, empresas, rng)
    alocacoes = gerar_alocacoes(contratos, bens, rng)
    return {'dCalendario': calendario, 'dEmpresa': empresas, 'dCliente': clientes,
            'dBem': bens, 'dContrato': contratos, 'bContratoBem': alocacoes,
            'fDisponibilidadeDiaria': gerar_disponibilidade_diaria(contratos, alocacoes, rng),
            'fFinanceiroMensal': gerar_financeiro_mensal(contratos, rng)}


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
