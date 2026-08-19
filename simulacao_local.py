"""
=============================================================================
  SIMULACAO LOCAL — Testa a logica sem nenhum hardware fisico
  
  Este script simula o canal de comunicacao inteiro na memoria RAM,
  usando duas threads que se comunicam por uma fila (queue.Queue).
  
  E como se a fibra optica, os Moxas e os USB-i485 fossem substituidos
  por um "tubo" na memoria do seu PC.
  
  Uso: python simulacao_local.py
  Nao precisa de nenhum hardware conectado!
=============================================================================
"""

import threading
import queue
import time
import random

# =============================================================================
# CONFIGURACOES DA SIMULACAO
# =============================================================================

BAUD_RATE     = 9600    # Apenas para exibir — nao afeta a simulacao em si
DATA_BITS     = 8
STOP_BITS     = 1
PARIDADE      = "N"
TOTAL_MSGS    = 10       # Quantas mensagens enviar antes de parar
DELAY_TX_MS   = 0.05    # Simula latencia da fibra (50 ms)
TAXA_ERRO_PCT = 10      # % de chance de corromper um byte (simula ruido no cabo)


# =============================================================================
# CANAL SIMULADO
# Dois objetos queue.Queue fazem o papel do cabo fisico (fibra + RS-485).
# canal_pc1_para_pc2: PC1 coloca dados aqui, PC2 le daqui
# canal_pc2_para_pc1: PC2 coloca dados aqui, PC1 le daqui
# =============================================================================
canal_pc1_para_pc2 = queue.Queue()
canal_pc2_para_pc1 = queue.Queue()

# Evento para sinalizar que a simulacao deve terminar
encerrar = threading.Event()


def simular_ruido(dados: bytes) -> bytes:
    """
    Simula corrupcao de dados causada por interferencia eletromagnetica.
    Com TAXA_ERRO_PCT% de probabilidade, altera um byte aleatorio.
    Isso mostra o que acontece quando o cabo RS-485 nao esta bem terminado
    (sem o resistor de 120 ohm) ou ha muito ruido eletrico na fabrica.
    """
    if random.randint(1, 100) <= TAXA_ERRO_PCT:
        lista = bytearray(dados)
        idx = random.randint(0, len(lista) - 1)
        lista[idx] ^= 0xFF  # Inverte os bits do byte (corrupcao maxima)
        print(f"    [RUIDO] Byte {idx} corrompido! {dados[idx]:08b} -> {lista[idx]:08b}")
        return bytes(lista)
    return dados


def thread_transmissor():
    """
    Simula o PC 1 + USB-i485(1) + Moxa 1.
    Envia mensagens numeradas e aguarda confirmacao (ACK) do PC 2.
    """
    print("[PC1] Thread do transmissor iniciada.")
    print(f"[PC1] Configuracao: {BAUD_RATE} baud, {DATA_BITS}N{STOP_BITS}")
    time.sleep(0.2)  # Aguarda o receptor estar pronto

    for i in range(1, TOTAL_MSGS + 1):
        if encerrar.is_set():
            break

        mensagem = f"MSG:{i:04d} | Redes Industriais | PC1->PC2"
        dados = (mensagem + "\n").encode("utf-8")

        # --- Simula a travessia pelo canal fisico ---
        dados_na_linha = simular_ruido(dados)
        time.sleep(DELAY_TX_MS)  # Latencia da fibra optica

        canal_pc1_para_pc2.put(dados_na_linha)
        print(f"[PC1] [TX] Enviado #{i:04d}: {repr(mensagem)}")

        # Aguarda ACK do PC 2
        try:
            resposta_bytes = canal_pc2_para_pc1.get(timeout=3.0)
            resposta = resposta_bytes.decode("utf-8", errors="replace").strip()
            print(f"[PC1] [RX] ACK recebido: {repr(resposta)}")
        except queue.Empty:
            print(f"[PC1] [WARN] Timeout - nenhum ACK para MSG:{i:04d}")

        time.sleep(0.5)

    print("\n[PC1] Todas as mensagens enviadas. Encerrando.")
    encerrar.set()


def thread_receptor():
    """
    Simula o PC 2 + USB-i485(2) + Moxa 2.
    Recebe mensagens e envia confirmacao (ACK) de volta.
    """
    print("[PC2] Thread do receptor iniciada. Aguardando mensagens...\n")
    contador_rx = 0

    while not encerrar.is_set():
        try:
            dados_brutos = canal_pc1_para_pc2.get(timeout=0.5)
        except queue.Empty:
            continue

        mensagem = dados_brutos.decode("utf-8", errors="replace").strip()
        contador_rx += 1
        timestamp = time.strftime("%H:%M:%S")

        # Verifica se o dado chegou corrompido (nao termina com formato esperado)
        if not mensagem.startswith("MSG:"):
            print(f"[PC2] [ERRO] Dado corrompido recebido! Raw={repr(dados_brutos)}")
            continue

        print(f"[PC2] [RX] [{timestamp}] #{contador_rx:04d} -> {repr(mensagem)}")

        # Envia ACK de volta pelo canal inverso
        ack = f"ACK:{contador_rx:04d} | OK"
        time.sleep(DELAY_TX_MS)
        canal_pc2_para_pc1.put((ack + "\n").encode("utf-8"))
        print(f"[PC2] [TX] ACK enviado: {repr(ack)}")

    print("\n[PC2] Receptor encerrado.")


def main():
    print("=" * 60)
    print("  SIMULACAO LOCAL — RS-485 via Fibra Optica")
    print(f"  Configuracao: {BAUD_RATE} baud | {DATA_BITS}N{STOP_BITS} | sem hardware")
    print(f"  Mensagens: {TOTAL_MSGS} | Latencia simulada: {DELAY_TX_MS*1000:.0f}ms | Ruido: {TAXA_ERRO_PCT}%")
    print("=" * 60)
    print()
    print("LEGENDA:")
    print("  [PC1] = simula o computador 1 (transmissor)")
    print("  [PC2] = simula o computador 2 (receptor)")
    print("  [RUIDO] = simula interferencia eletromagnetica no cabo")
    print()

    # Cria as duas threads (uma por PC)
    t_tx = threading.Thread(target=thread_transmissor, name="PC1-TX", daemon=True)
    t_rx = threading.Thread(target=thread_receptor,    name="PC2-RX", daemon=True)

    # Inicia o receptor primeiro (ele deve estar ouvindo antes do TX comecar)
    t_rx.start()
    t_tx.start()

    # Aguarda ambas terminarem
    t_tx.join()
    t_rx.join(timeout=3.0)

    print("\n" + "=" * 60)
    print("  Simulacao concluida!")
    print("  Se voce viu mensagens sendo enviadas e ACKs chegando,")
    print("  a logica do software esta correta.")
    print("  Amanha, basta trocar as filas (queue) pela porta COM real.")
    print("=" * 60)


if __name__ == "__main__":
    main()
