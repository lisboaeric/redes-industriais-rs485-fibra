"""
=============================================================================
  UTILITARIO: Listar portas COM disponiveis no sistema
  Execute este script para descobrir qual COM foi atribuida ao USB-i485.

  Uso: python listar_portas.py
=============================================================================
"""

import serial.tools.list_ports


def listar_portas():
    print("=" * 60)
    print("  Portas COM disponiveis no sistema")
    print("=" * 60)

    portas = list(serial.tools.list_ports.comports())

    if not portas:
        print("\n[AVISO] Nenhuma porta COM encontrada.")
        print("        Verifique se o USB-i485 esta conectado ao USB.")
        return

    print(f"\n{'Porta':<10} {'Descricao':<40} {'Hardware ID'}")
    print("-" * 80)

    for p in sorted(portas):
        print(f"{p.device:<10} {(p.description or 'N/A'):<40} {p.hwid or 'N/A'}")

    print(f"\n[INFO] Total: {len(portas)} porta(s) encontrada(s)")
    print("\nDica: Procure por 'USB Serial', 'CH340', 'CP210x' ou 'FTDI'")
    print("      Esse e provavelmente o conversor Novus USB-i485.")


if __name__ == "__main__":
    listar_portas()
