# src/fila_sqs_mock.py

"""Módulo que simula a Fila SQS usando uma lista em memória."""

fila_mensagens = []

def enviar_para_fila(mensagem: dict):
    """Adiciona uma mensagem (lance) à fila."""
    print(f"[SQS-MOCK] Mensagem adicionada: {mensagem['usuario']} com R${mensagem['valor']:.2f}")
    fila_mensagens.append(mensagem)

def receber_da_fila():
    """Retorna e remove a próxima mensagem da fila (FIFO)."""
    if fila_mensagens:
        mensagem = fila_mensagens.pop(0)
        print("[SQS-MOCK] Mensagem recebida e removida da fila.")
        return mensagem
    return None

def checar_tamanho_fila():
    """Retorna o número de mensagens pendentes."""
    return len(fila_mensagens)