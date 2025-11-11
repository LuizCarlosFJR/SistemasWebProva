# src/lambda_api_bid.py

"""Simula a Lambda acionada pelo API Gateway para receber um lance."""

from .fila_sqs_mock import enviar_para_fila

def handler(event: dict):
    """Função principal da Lambda para receber e enfileirar um lance."""
    try:
        produto_id = event.get('produto_id')
        valor_lance = event.get('valor_lance')
        usuario = event.get('usuario')

        # 1. Validação
        if not all([produto_id, valor_lance, usuario]):
            return {"statusCode": 400, "body": "Dados do lance incompletos."}

        if not isinstance(valor_lance, (int, float)) or valor_lance <= 0:
             return {"statusCode": 400, "body": "Valor do lance inválido."}

        # 2. Prepara e Envia para a Fila SQS
        mensagem_lance = {
            "produto_id": produto_id,
            "valor": float(valor_lance),
            "usuario": usuario
        }
        enviar_para_fila(mensagem_lance)

        return {"statusCode": 202, "body": "Lance recebido e encaminhado para processamento assíncrono."}

    except Exception as e:
        print(f"Erro na Lambda de API: {e}")
        return {"statusCode": 500, "body": f"Erro interno: {str(e)}"}