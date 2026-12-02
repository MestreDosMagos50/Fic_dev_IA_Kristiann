"""Entrada para cron/systemd; sem interação e sem chamadas ao modelo."""
import argparse
import json
from pathlib import Path

from privacidade import expurgar


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('banco', type=Path)
    parser.add_argument('--dias', type=int, default=30)
    args = parser.parse_args()
    if not args.banco.is_file():
        parser.error('Banco não encontrado; não será criado um arquivo vazio.')
    print(json.dumps(expurgar(args.banco, dias=args.dias), ensure_ascii=False, indent=2))
