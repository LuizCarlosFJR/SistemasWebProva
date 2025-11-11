# src/app_gateway.py

"""Simula o API Gateway usando Flask, roteando para as "Lambdas"."""

from flask import Flask, request, jsonify
import json
import os
from .lambda_api_bid import handler as lambda_bid_handler
from .lambda_proc_queue import handler as lambda_proc_handler, finalizar_leilao
from .fila_sqs_mock import checar_tamanho_fila

app = Flask(__name__)

# Caminho para o arquivo de dados
DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'schema', 'leilao.json')

def _carregar_status_simples():
    """Carrega apenas os dados essenciais para o status."""
    try:
        with open(DATA_PATH, 'r') as f:
            dados = json.load(f)
            return {
                "produto": dados.get("nome_produto"),
                "lance_atual": dados.get("lance_atual"),
                "vencedor_atual": dados.get("vencedor_atual"),
                "finalizado": dados.get("leilao_finalizado")
            }
    except Exception:
        return {"erro": "Não foi possível carregar o status inicial do leilão."}

@app.route('/lance', methods=['POST'])
def fazer_lance():
    """
    Endpoint: /lance
    Ação: Aciona a Lambda_api_bid.
    """
    event_data = request.get_json()
    # Chama a função que simula a Lambda
    response = lambda_bid_handler(event_data)
    return jsonify({"mensagem": response.get("body")}), response.get("statusCode")

@app.route('/processar-fila', methods=['POST'])
def processar_fila():
    """
    Endpoint: /processar-fila
    Ação: Simula o acionamento manual da Lambda_proc_queue pelo evento SQS.
    """
    # Chama a função que simula a Lambda
    response = lambda_proc_handler()
    return jsonify({"resultado_processamento": response.get("resultado")}), 200

@app.route('/status', methods=['GET'])
def status_leilao():
    """
    Endpoint: /status
    Ação: Retorna o estado atual do leilão e o status da fila.
    """
    status = _carregar_status_simples()
    status["fila_pendente"] = checar_tamanho_fila()
    return jsonify(status), 200

@app.route('/finalizar', methods=['POST'])
def finalizar():
    """
    Endpoint: /finalizar
    Ação: Aciona a função para encerrar o leilão.
    """
    resultado = finalizar_leilao()
    return jsonify({"mensagem": resultado}), 200

if __name__ == '__main__':
    print("Iniciando Microsserviços de Leilão Local (API Gateway - Flask)...")
    app.run(debug=True, port=5000)