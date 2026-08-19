# Redes Industriais — Comunicacao RS-485 via Fibra Optica

Projeto pratico da disciplina de Redes Industriais.  
Implementa comunicacao serial RS-485 Half-Duplex entre dois computadores usando conversores **USB-i485 (Novus)** e **Moxa (RS-485 <-> Fibra Optica)**, com software desenvolvido em Python sem uso de drivers/softwares proprietarios.

## Arquitetura

```
[PC 1] --USB--> [USB-i485 (1)] --RS-485--> [Moxa 1] ==FIBRA== [Moxa 2] --RS-485--> [USB-i485 (2)] --USB--> [PC 2]
```

## Arquivos

| Arquivo | Descricao |
|---|---|
| `pc1_transmissor.py` | Roda no PC 1 — envia mensagens e aguarda ACK |
| `pc2_receptor.py` | Roda no PC 2 — recebe mensagens e responde ACK |
| `simulacao_local.py` | Simula toda a comunicacao sem hardware (para testes) |
| `listar_portas.py` | Lista portas COM disponiveis (para identificar USB-i485) |
| `requirements.txt` | Dependencias Python |

## Dependencias

```bash
pip install -r requirements.txt
```

## Como usar

### 1. Testar sem hardware (simulacao local)
```bash
python simulacao_local.py
```

### 2. Com hardware real

**Passo 1** — Descobrir a porta COM do USB-i485 em cada PC:
```bash
python listar_portas.py
```

**Passo 2** — Editar `PORTA_COM` em cada script com o valor correto (ex: `"COM3"`).

**Passo 3** — Iniciar o receptor **primeiro** no PC 2:
```bash
python pc2_receptor.py
```

**Passo 4** — Iniciar o transmissor no PC 1:
```bash
python pc1_transmissor.py
```

## Configuracao do Hardware

### OP Mode Switch (Moxa 1 e Moxa 2)
| Switch | Posicao | Motivo |
|--------|---------|--------|
| SW1 | OFF | - |
| SW2 | ON | Modo RS-485 2-Wire (Half-Duplex) |
| SW3 | OFF | Modo Point-to-Point |
| SW4 | ON | Resistor de terminacao 120 ohm |

### Conexao USB-i485 <-> Moxa (cada lado)
- `Tx+ (pino 7)` do USB-i485 -> `RX+/D+` do Moxa
- `Tx- (pino 6)` do USB-i485 -> `RX-/D-` do Moxa
- `GND (pino 5)` do USB-i485 -> `GND` do Moxa
- `MOD 4`: **Desconectado** (ativa modo automatico RS-485)

### Fibra Optica (cruzada)
- `TX` do Moxa 1 -> `RX` do Moxa 2
- `RX` do Moxa 1 -> `TX` do Moxa 2

## Parametros de Comunicacao Serial
| Parametro | Valor |
|-----------|-------|
| Baud Rate | 9600 bps |
| Data Bits | 8 |
| Stop Bits | 1 |
| Paridade | Nenhuma (N) |
| Flow Control | Nenhum |

> **Importante:** Ambos os PCs devem usar os mesmos parametros.
