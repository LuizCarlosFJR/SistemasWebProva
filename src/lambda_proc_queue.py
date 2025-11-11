# src/lambda_proc_queue.py

"""Simula a Lambda acionada pela Fila SQS para processar lances."""

import json
from .fila_sqs_mock import receber_da_fila
import os

# Define o caminho para o arquivo de persistência
DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'schema', 'leilao.json')

def _carregar_dados():
    """Carrega o estado do leilão."""
    try:
        with open(DATA_PATH, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        # Retorna um estado inicial seguro caso o arquivo não exista ou esteja corrompido
        return {
            "produto_id": "P001", "nome_produto": "Artefato Raro",
            "lance_atual": 0.0, "vencedor_atual": "Nenhum",
            "leilao_finalizado": False, "lances_recebidos": []
        }

def _salvar_dados(dados: dict):
    """Salva o novo estado do leilão."""
    with open(DATA_PATH, 'w') as f:
        json.dump(dados, f, indent=2)

def handler():
    """Função principal da Lambda para processar um lance da fila."""
    # 1. Recebe a mensagem (o lance) da fila
    mensagem_lance = receber_da_fila()

    if not mensagem_lance:
        return {"resultado": "Nenhuma mensagem na fila para processar."}

    # 2. Carrega o estado atual
    dados_leilao = _carregar_dados()
    
    lance = mensagem_lance.get("valor", 0.0)
    usuario = mensagem_lance.get("usuario")
    lance_atual = dados_leilao.get("lance_atual", 0.0)

    if dados_leilao.get("leilao_finalizado"):
        return {"resultado": "Leilão já finalizado, lance ignorado."}

    # 3. Lógica de Processamento
    if lance > lance_atual:
        # Novo lance é o vencedor
        dados_leilao["lance_atual"] = lance
        dados_leilao["vencedor_atual"] = usuario
        
        resultado_msg = f"NOVO VENCEDOR: {usuario} com R${lance:.2f}"
    else:
        resultado_msg = f"Lance de {usuario} (R${lance:.2f}) rejeitado. Atual: R${lance_atual:.2f}."

    # 4. Atualiza o registro de lances e salva o estado
    dados_leilao["lances_recebidos"].append(resultado_msg)
    _salvar_dados(dados_leilao)
        
    return {"resultado": resultado_msg}

def finalizar_leilao():
    """Função de suporte para finalizar o leilão e salvar o vencedor."""
    dados_leilao = _carregar_dados()
    if not dados_leilao.get("leilao_finalizado"):
        dados_leilao["leilao_finalizado"] = True
        _salvar_dados(dados_leilao)
        vencedor = dados_leilao.get('vencedor_atual')
        lance = dados_leilao.get('lance_atual')
        return f"Leilão finalizado. Vencedor definitivo: {vencedor} com R${lance:.2f}!"
    return "Leilão já estava finalizado."