"""
=============================================================================
  PROJETO: Redes Industriais - Comunicacao RS-485 via Fibra Optica
  ARQUIVO:  pc2_receptor.py
  LADO:     PC 2 (Receptor / Escravo)
  CADEIA:   PC1 -> USB-i485(1) -> Moxa 1 == FIBRA == Moxa 2 -> USB-i485(2) -> PC2
=============================================================================

IMPORTANTE: Os parametros abaixo DEVEM ser identicos ao pc1_transmissor.py!
            Baud Rate, Data Bits, Stop Bits e Paridade precisam combinar.

DEPENDENCIAS:
    pip install pyserial
=============================================================================
"""

import serial
import time
import sys

# =============================================================================
# CONFIGURACOES - Devem ser IDENTICAS as do pc1_transmissor.py
# =============================================================================

PORTA_COM  = "COM4"   # <- Mude para a porta COM do USB-i485 no PC 2
BAUD_RATE  = 9600     # DEVE ser igual ao PC 1
DATA_BITS  = 8
STOP_BITS  = 1
PARIDADE   = "N"      # N=None, E=Even, O=Odd
TIMEOUT_RX = None     # None = bloqueia indefinidamente ate receber dados

MAPA_PARIDADE = {
    "N": serial.PARITY_NONE,
    "E": serial.PARITY_EVEN,
    "O": serial.PARITY_ODD,
}
MAPA_STOP_BITS = {
    1: serial.STOPBITS_ONE,
    2: serial.STOPBITS_TWO,
}
MAPA_DATA_BITS = {
    7: serial.SEVENBITS,
    8: serial.EIGHTBITS,
}


def abrir_porta() -> serial.Serial:
    """
    Abre e configura a porta serial do PC 2.

    Parametros identicos ao PC 1 - ambos precisam "falar a mesma lingua".
    timeout=None faz readline() bloquear ate receber '\n',
    ideal para um receptor que deve ficar sempre escutando.
    """
    print(f"[INFO] Abrindo {PORTA_COM} @ {BAUD_RATE} baud...")

    porta = serial.Serial(
        port=PORTA_COM,
        baudrate=BAUD_RATE,
        bytesize=MAPA_DATA_BITS[DATA_BITS],
        stopbits=MAPA_STOP_BITS[STOP_BITS],
        parity=MAPA_PARIDADE[PARIDADE],
        timeout=TIMEOUT_RX,
        rtscts=False,
        dsrdtr=False,
        xonxoff=False,
    )

    porta.reset_input_buffer()
    porta.reset_output_buffer()

    print(f"[OK]   Porta aberta: {porta.name}")
    print(f"       Baud={BAUD_RATE} | Bits={DATA_BITS} | Stop={STOP_BITS} | Paridade={PARIDADE}")
    return porta


def receber_mensagem(porta: serial.Serial) -> str | None:
    """
    Aguarda e le uma linha completa da porta serial.

    readline() le ate encontrar '\n' (nosso delimitador de frame).
    decode() converte bytes -> string, substituindo bytes invalidos por '?'.
    strip() remove espacos e newlines das bordas.
    """
    dados_brutos = porta.readline()
    if dados_brutos:
        return dados_brutos.decode("utf-8", errors="replace").strip()
    return None


def enviar_echo(porta: serial.Serial, mensagem_original: str) -> None:
    """
    Envia um ACK (acknowledgment) de volta ao PC 1.

    Isso torna a comunicacao Half-Duplex sequencial:
    PC1 envia -> PC2 recebe -> PC2 confirma -> PC1 aguarda confirmacao.
    """
    resposta = f"ACK | Recebido: {mensagem_original}"
    porta.write((resposta + "\n").encode("utf-8"))
    print(f"[TX]   Echo enviado: {repr(resposta)}")


def main():
    print("=" * 60)
    print("  PC 2 - RECEPTOR / ESCRAVO")
    print("  RS-485 via Fibra Optica (USB-i485 + Moxa)")
    print("=" * 60)

    try:
        porta = abrir_porta()
    except serial.SerialException as e:
        print(f"\n[ERRO] Nao foi possivel abrir a porta: {e}")
        print("       Verifique se o USB-i485 esta conectado e a porta COM esta correta.")
        sys.exit(1)

    print("\n[INFO] Aguardando mensagens do PC 1... (Ctrl+C para parar)\n")

    contador_rx = 0

    try:
        while True:
            mensagem = receber_mensagem(porta)
            if mensagem:
                contador_rx += 1
                timestamp = time.strftime("%H:%M:%S")
                print(f"[RX] [{timestamp}] #{contador_rx:04d} -> {repr(mensagem)}")
                enviar_echo(porta, mensagem)

    except KeyboardInterrupt:
        print("\n\n[INFO] Receptor interrompido pelo usuario.")
    finally:
        if porta.is_open:
            porta.close()
            print("[INFO] Porta fechada.")


if __name__ == "__main__":
    main()
