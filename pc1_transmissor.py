"""
=============================================================================
  PROJETO: Redes Industriais - Comunicacao RS-485 via Fibra Optica
  ARQUIVO:  pc1_transmissor.py
  LADO:     PC 1 (Transmissor / Mestre)
  CADEIA:   PC1 -> USB-i485(1) -> Moxa 1 == FIBRA == Moxa 2 -> USB-i485(2) -> PC2
=============================================================================

DEPENDENCIAS:
    pip install pyserial

COMO DESCOBRIR SUA PORTA COM:
    Windows: Gerenciador de Dispositivos -> Portas (COM e LPT)
             Procure por algo como "USB Serial Port (COM3)"
=============================================================================
"""

import serial
import time
import sys

# =============================================================================
# CONFIGURACOES - Altere aqui conforme necessario
# =============================================================================

PORTA_COM     = "COM3"   # <- Mude para a porta COM do USB-i485 no SEU PC
BAUD_RATE     = 9600     # Velocidade: bits por segundo. DEVE ser igual no PC 2.
DATA_BITS     = 8        # Bits de dados por frame (padrao industrial = 8)
STOP_BITS     = 1        # Bits de parada: 1 ou 2
PARIDADE      = "N"      # N=None, E=Even (par), O=Odd (impar)
TIMEOUT_RX    = 2.0      # Segundos para aguardar resposta antes de desistir
INTERVALO_MSG = 1.0      # Intervalo em segundos entre cada mensagem enviada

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
    Abre e configura a porta serial.

    O objeto serial.Serial() define o "idioma" de comunicacao.
    Se PC1 e PC2 usarem parametros diferentes, os bytes chegam corrompidos
    (framing error).

    O USB-i485 com MOD 4 desconectado gerencia o driver RS-485 automaticamente,
    entao nao precisamos de hardware flow control (rtscts=False).
    """
    print(f"[INFO] Tentando abrir {PORTA_COM} @ {BAUD_RATE} baud...")

    porta = serial.Serial(
        port=PORTA_COM,
        baudrate=BAUD_RATE,
        bytesize=MAPA_DATA_BITS[DATA_BITS],
        stopbits=MAPA_STOP_BITS[STOP_BITS],
        parity=MAPA_PARIDADE[PARIDADE],
        timeout=TIMEOUT_RX,
        rtscts=False,   # Sem hardware flow control
        dsrdtr=False,
        xonxoff=False,  # Sem software flow control
    )

    porta.reset_input_buffer()
    porta.reset_output_buffer()

    print(f"[OK]   Porta aberta: {porta.name}")
    print(f"       Baud={BAUD_RATE} | Bits={DATA_BITS} | Stop={STOP_BITS} | Paridade={PARIDADE}")
    return porta


def enviar_mensagem(porta: serial.Serial, mensagem: str) -> None:
    """
    Codifica a string como bytes e escreve na porta serial.

    O RS-485 transmite bytes brutos - nao strings. encode() converte
    a string Python em sequencia de bytes. '\n' serve como delimitador
    de frame (o receptor sabe que a mensagem acabou quando ve '\n').
    """
    dados = (mensagem + "\n").encode("utf-8")
    bytes_escritos = porta.write(dados)
    print(f"[TX]   Enviado ({bytes_escritos} bytes): {repr(mensagem)}")


def aguardar_resposta(porta: serial.Serial) -> str | None:
    """
    Aguarda uma linha de resposta do PC 2.

    readline() bloqueia ate receber '\n' ou ate o timeout estourar.
    """
    resposta_bytes = porta.readline()
    if resposta_bytes:
        resposta = resposta_bytes.decode("utf-8", errors="replace").strip()
        print(f"[RX]   Resposta recebida: {repr(resposta)}")
        return resposta
    else:
        print("[WARN] Timeout - nenhuma resposta recebida.")
        return None


def main():
    print("=" * 60)
    print("  PC 1 - TRANSMISSOR / MESTRE")
    print("  RS-485 via Fibra Optica (USB-i485 + Moxa)")
    print("=" * 60)

    try:
        porta = abrir_porta()
    except serial.SerialException as e:
        print(f"\n[ERRO] Nao foi possivel abrir a porta: {e}")
        print("       Verifique se o USB-i485 esta conectado e se a porta COM esta correta.")
        sys.exit(1)

    contador = 0
    print("\n[INFO] Iniciando transmissao. Pressione Ctrl+C para parar.\n")

    try:
        while True:
            contador += 1
            mensagem = f"MSG:{contador:04d} | Redes Industriais | PC1->PC2"
            enviar_mensagem(porta, mensagem)
            aguardar_resposta(porta)
            time.sleep(INTERVALO_MSG)

    except KeyboardInterrupt:
        print("\n\n[INFO] Interrompido pelo usuario.")
    finally:
        if porta.is_open:
            porta.close()
            print("[INFO] Porta fechada.")


if __name__ == "__main__":
    main()
