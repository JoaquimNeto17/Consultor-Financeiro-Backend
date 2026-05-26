# config.py - Consultor Financeiro Pessoal (Configurações e Constantes)

from decimal import Decimal, getcontext
from typing import Dict, List, Tuple

# Configuração para precisão com dinheiro (2 casas decimais)
getcontext().prec = 10

# ==================== CLASSIFICAÇÃO ESTRUTURADA ====================

CATEGORIAS = {
    "NECESSIDADES": {
        "moradia": {
            "palavras_chave": ["aluguel", "condominio", "condomínio", "iptu", "financiamento", "prestação casa", "hipoteca"],
            "limite_minimo": 0,
            "limite_maximo": 0.35,  # 35% da renda
            "critica": "Acima de 35% compromete demais o orçamento",
            "icone": "🏠"
        },
        "alimentacao_basica": {
            "palavras_chave": ["supermercado", "feira", "mercearia", "comida básica", "arroz", "feijão", "mercado", "hipermercado"],
            "limite_minimo": 0.05,  # mínimo 5% (impossível gastar menos)
            "limite_maximo": 0.15,  # 15% da renda
            "critica": "Gastos com comida acima de 15% indicam desperdício",
            "icone": "🍎"
        },
        "transporte_essencial": {
            "palavras_chave": ["ônibus", "onibus", "metro", "trem", "passagem", "transporte público", "gasolina trabalho", "vt", "vale transporte"],
            "limite_minimo": 0.03,
            "limite_maximo": 0.12,
            "critica": "Transporte não pode passar de 12% da renda",
            "icone": "🚌"
        },
        "saude": {
            "palavras_chave": ["plano saúde", "médico", "dentista", "farmacia", "remédio", "remedio", "exame", "consulta", "hospital", "clinica"],
            "limite_minimo": 0,
            "limite_maximo": 0.10,
            "critica": "Mais que 10% da renda em saúde? Reveja plano ou hábitos",
            "icone": "🏥"
        },
        "educacao_essencial": {
            "palavras_chave": ["escola", "faculdade", "curso técnico", "material escolar", "livro didático", "universidade"],
            "limite_minimo": 0,
            "limite_maximo": 0.10,
            "critica": "Educação é investimento, mas acima de 10% pesa",
            "icone": "📚"
        }
    },
    
    "DESEJOS": {
        "alimentacao_extra": {
            "palavras_chave": ["ifood", "restaurante", "delivery", "lanche", "pizzaria", "comida fora", "fast food", "sushi", "hamburguer"],
            "limite_maximo": 0.08,
            "critica": "Comer fora demais atrapalha a economia",
            "icone": "🍕"
        },
        "lazer": {
            "palavras_chave": ["cinema", "teatro", "show", "bar", "festa", "happy hour", "balada", "parque", "diversão"],
            "limite_maximo": 0.07,
            "critica": "Lazer acima de 7% é luxo desnecessário",
            "icone": "🎬"
        },
        "assinaturas": {
            "palavras_chave": ["netflix", "spotify", "amazon prime", "disney+", "hbo", "streaming", "academia", "gym", "paramount", "star+", "apple tv"],
            "limite_maximo": 0.05,
            "critica": "Assinaturas são um dos maiores vilões das finanças",
            "icone": "📺"
        },
        "shopping": {
            "palavras_chave": ["roupa", "calçado", "shopping", "magazine", "loja", "vestuário", "camisa", "calça", "tênis", "tenis"],
            "limite_maximo": 0.05,
            "critica": "Compras por impulso destroem o orçamento",
            "icone": "🛍️"
        },
        "viagem": {
            "palavras_chave": ["viagem", "hotel", "passagem aérea", "airbnb", "resort", "hospedagem"],
            "limite_maximo": 0.10,
            "critica": "Viagem é planejamento, não impulso",
            "icone": "✈️"
        },
        "outros": {
            "palavras_chave": [],
            "limite_maximo": 0.10,
            "critica": "Revise esses gastos, podem ser desnecessários",
            "icone": "📦"
        }
    },
    
    "INVESTIMENTO": {
        "economia": {
            "palavras_chave": ["poupança", "investimento", "reserva", "cdb", "tesouro", "fii", "ações", "acoes", "renda fixa"],
            "obrigatorio": True,
            "meta_minima": 0.20,  # 20% da renda
            "icone": "💰"
        },
        "quitar_dividas": {
            "palavras_chave": ["cartão", "fatima", "parcela", "financiamento", "empréstimo", "emprestimo", "dívida", "divida", "credito"],
            "prioritario": True,
            "icone": "⚡"
        }
    }
}

# ==================== REGRAS DE VALIDAÇÃO ====================

VALIDACOES = {
    "renda_minima": Decimal("100.00"),  # Não aceita renda irreal
    "gasto_minimo": Decimal("1.00"),    # Gasto abaixo disso ignora
    "gasto_maximo_individual": Decimal("50000.00"),  # Valor máximo por gasto
    "total_gastos_maximo": Decimal("1000000.00"),
    "percentual_alerta_vermelho": 0.30,  # Acima disso é emergência
    "percentual_alerta_laranja": 0.20,   # Acima disso é atenção
    "percentual_ideal_necessidades": 0.50,  # 50% da renda
    "percentual_ideal_desejos": 0.30,      # 30% da renda
    "percentual_ideal_investimento": 0.20,  # 20% da renda
}

# ==================== MENSAGENS E METAS ====================

METAS_URGENTES = {
    "endividamento": {
        "condicao": "dividas > 0.30 * renda",
        "titulo": "🚨 EMERGÊNCIA: ENDIVIDAMENTO GRAVE",
        "meta": "Pare de gastar com DESEJOS imediatamente",
        "acao": "Use 100% da sobra para quitar dívidas",
        "prazo": "Imediato"
    },
    "sem_reserva": {
        "condicao": "economia == 0 and sobra < 0.05 * renda",
        "titulo": "🏦 CONSTRUIR RESERVA DE EMERGÊNCIA",
        "meta": "Construa reserva de emergência de R$ 5.000",
        "acao": "Corte qualquer DESEJO não essencial",
        "prazo": "6 meses"
    },
    "gastos_desejos_alto": {
        "condicao": "gastos_desejos > 0.40 * renda",
        "titulo": "🎮 REDUÇÃO DE DESEJOS",
        "meta": "Reduza DESEJOS para 30% da renda",
        "acao": "Liste 3 assinaturas para cancelar hoje",
        "prazo": "30 dias"
    },
    "moradia_alta": {
        "condicao": "moradia > 0.35 * renda",
        "titulo": "🏠 MORADIA ACIMA DO IDEAL",
        "meta": "Reduzir gastos com moradia",
        "acao": "Considere mudar para um local mais barato ou negociar aluguel",
        "prazo": "3 meses"
    }
}

DICAS_ESPECIFICAS = {
    "assinaturas": "Some todas assinaturas. Cancele o que você não usou nos últimos 30 dias. Economia média: R$ 100/mês.",
    "alimentacao_extra": "Ifood custa 3x mais que comida caseira. Cozinhe 2x por semana. Economia: até R$ 300/mês.",
    "shopping": "Espere 48h antes de comprar. Se ainda quiser, pesquise preço. Economia: 30% do valor.",
    "transporte_essencial": "Use bicicleta ou ande em trajetos curtos. Economiza saúde e dinheiro.",
    "moradia": "Moradia não deve passar de 35%. Se passou, considere mudar ou negociar aluguel.",
    "lazer": "Busque opções gratuitas: parques, bibliotecas, eventos culturais gratis.",
    "economia": "O segredo não é ganhar mais, é gastar menos do que se ganha.",
    "cartao_credito": "Evite parcelar compras. Parcelamento esconde o custo real."
}

# ==================== FUNÇÕES DE UTILIDADE ====================

def validar_valor(valor: float, nome_campo: str) -> Decimal:
    """Valida e converte valores com segurança"""
    try:
        dec = Decimal(str(valor))
        if dec < 0:
            raise ValueError(f"{nome_campo} não pode ser negativo")
        if nome_campo == "renda" and dec < VALIDACOES["renda_minima"]:
            raise ValueError(f"Renda mínima é R$ {VALIDACOES['renda_minima']}")
        if nome_campo == "gasto" and dec < VALIDACOES["gasto_minimo"]:
            raise ValueError(f"Gasto mínimo é R$ {VALIDACOES['gasto_minimo']}")
        return dec
    except Exception as e:
        raise ValueError(f"Valor inválido para {nome_campo}: {e}")

def classificar_gasto(descricao: str) -> Tuple[str, str]:
    """Retorna (categoria_principal, subcategoria) baseado no nome do gasto"""
    descricao = descricao.lower().strip()
    
    # Primeiro verifica em NECESSIDADES
    for subcat, dados in CATEGORIAS["NECESSIDADES"].items():
        for palavra in dados.get("palavras_chave", []):
            if palavra in descricao:
                return ("NECESSIDADES", subcat)
    
    # Depois verifica em DESEJOS
    for subcat, dados in CATEGORIAS["DESEJOS"].items():
        for palavra in dados.get("palavras_chave", []):
            if palavra in descricao:
                return ("DESEJOS", subcat)
    
    # Depois verifica em INVESTIMENTO
    for subcat, dados in CATEGORIAS["INVESTIMENTO"].items():
        for palavra in dados.get("palavras_chave", []):
            if palavra in descricao:
                return ("INVESTIMENTO", subcat)
    
    # Se não encontrou, classifica como "OUTROS" dentro de DESEJOS
    return ("DESEJOS", "outros")

def obter_icone_categoria(grupo: str, subcategoria: str) -> str:
    """Retorna o ícone para uma categoria"""
    if grupo in CATEGORIAS and subcategoria in CATEGORIAS[grupo]:
        return CATEGORIAS[grupo][subcategoria].get("icone", "📌")
    return "📌"

def obter_limite_maximo(grupo: str, subcategoria: str) -> float:
    """Retorna o limite máximo (% da renda) para uma subcategoria"""
    if grupo in CATEGORIAS and subcategoria in CATEGORIAS[grupo]:
        return CATEGORIAS[grupo][subcategoria].get("limite_maximo", 1.0)
    return 1.0

def gerar_mensagem_alerta(categoria: str, percentual: float, limite: float) -> str:
    """Gera mensagem de alerta baseada no percentual gasto"""
    excesso = percentual - limite
    if excesso <= 0:
        return "✅ Dentro do ideal"
    elif excesso <= 0.05:
        return f"⚠️ {excesso*100:.0f}% acima. Atenção!"
    elif excesso <= 0.15:
        return f"🔴 {excesso*100:.0f}% acima. Corte urgente!"
    else:
        return f"💀 {excesso*100:.0f}% acima. Emergência financeira!"

def calcular_status_financeiro(percentual_sobra: float) -> dict:
    """Calcula o status financeiro baseado na sobra percentual"""
    if percentual_sobra < 0:
        return {"status": "CRÍTICO", "cor": "🔴", "mensagem": "Você está gastando mais do que ganha!"}
    elif percentual_sobra < 5:
        return {"status": "ATENÇÃO", "cor": "🟠", "mensagem": "Sobra muito baixa. Risco de endividamento."}
    elif percentual_sobra < 10:
        return {"status": "ALERTA", "cor": "🟡", "mensagem": "Sobra abaixo do ideal. Aumente sua reserva."}
    elif percentual_sobra < 20:
        return {"status": "BOM", "cor": "🟢", "mensagem": "Você está no caminho certo!"}
    else:
        return {"status": "EXCELENTE", "cor": "💎", "mensagem": "Parabéns! Você poupa muito bem."}