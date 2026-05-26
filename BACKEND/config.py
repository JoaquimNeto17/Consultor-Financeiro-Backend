# config.py - Consultor Financeiro Pessoal (Versão Profissional)

"""
SISTEMA DE CLASSIFICAÇÃO FINANCEIRA - METODOLOGIA 50/30/20
- 50% NECESSIDADES (moradia, alimentação básica, transporte essencial, saúde)
- 30% DESEJOS (lazer, restaurantes, assinaturas, hobbies)
- 20% INVESTIMENTO/PAYDOWN (economia, quitar dívidas, investir)
"""

from decimal import Decimal, getcontext
from typing import Dict, List, Tuple

# Configuração para precisão com dinheiro (2 casas decimais)
getcontext().prec = 10

# ==================== CLASSIFICAÇÃO ESTRUTURADA ====================

CATEGORIAS = {
    "NECESSIDADES": {
        "moradia": {
            "palavras_chave": ["aluguel", "condominio", "iptu", "financiamento", "prestação casa"],
            "limite_minimo": 0,
            "limite_maximo": 0.35,  # 35% da renda
            "critica": "Acima de 35% compromete demais o orçamento"
        },
        "alimentacao_basica": {
            "palavras_chave": ["supermercado", "feira", "mercearia", "comida básica", "arroz", "feijão"],
            "limite_minimo": 0.05,  # mínimo 5% (impossível gastar menos)
            "limite_maximo": 0.15,  # 15% da renda
            "critica": "Gastos com comida acima de 15% indicam desperdício"
        },
        "transporte_essencial": {
            "palavras_chave": ["ônibus", "metro", "trem", "passagem", "transporte público", "gasolina trabalho"],
            "limite_minimo": 0.03,
            "limite_maximo": 0.12,
            "critica": "Transporte não pode passar de 12% da renda"
        },
        "saude": {
            "palavras_chave": ["plano saúde", "médico", "dentista", "farmacia", "remédio", "exame", "consulta"],
            "limite_minimo": 0,
            "limite_maximo": 0.10,
            "critica": "Mais que 10% da renda em saúde? Reveja plano ou hábitos"
        },
        "educacao_essencial": {
            "palavras_chave": ["escola", "faculdade", "curso técnico", "material escolar"],
            "limite_minimo": 0,
            "limite_maximo": 0.10,
            "critica": "Educação é investimento, mas acima de 10% pesa"
        }
    },
    
    "DESEJOS": {
        "alimentacao_extra": {
            "palavras_chave": ["ifood", "restaurante", "delivery", "lanche", "pizzaria", "comida fora"],
            "limite_maximo": 0.08,
            "critica": "Comer fora demais atrapalha a economia"
        },
        "lazer": {
            "palavras_chave": ["cinema", "teatro", "show", "bar", "festa", "happy hour", "balada"],
            "limite_maximo": 0.07,
            "critica": "Lazer acima de 7% é luxo desnecessário"
        },
        "assinaturas": {
            "palavras_chave": ["netflix", "spotify", "amazon prime", "disney+", "hbo", "streaming", "academia"],
            "limite_maximo": 0.05,
            "critica": "Assinaturas são um dos maiores vilões das finanças"
        },
        "shopping": {
            "palavras_chave": ["roupa", "calçado", "shopping", "magazine", "loja", "vestuário"],
            "limite_maximo": 0.05,
            "critica": "Compras por impulso destroem o orçamento"
        },
        "viagem": {
            "palavras_chave": ["viagem", "hotel", "passagem aérea", "airbnb", "resort"],
            "limite_maximo": 0.10,
            "critica": "Viagem é planejamento, não impulso"
        }
    },
    
    "INVESTIMENTO": {
        "economia": {
            "palavras_chave": ["poupança", "investimento", "reserva", "cdb", "tesouro", "fii", "ações"],
            "obrigatorio": True,
            "meta_minima": 0.20  # 20% da renda
        },
        "quitar_dividas": {
            "palavras_chave": ["cartão", "fatima", "parcela", "financiamento", "empréstimo", "dívida"],
            "prioritario": True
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
}

# ==================== MENSAGENS E METAS ====================

METAS_URGENTES = {
    "endividamento": {
        "condicao": "dividas > 0.30 * renda",
        "meta": "Pare de gastar com DESEJOS imediatamente",
        "acao": "Use 100% da sobra para quitar dívidas"
    },
    "sem_reserva": {
        "condicao": "economia == 0 and sobra < 0.05 * renda",
        "meta": "Construa reserva de emergência de R$ 5.000",
        "acao": "Corte qualquer DESEJO não essencial"
    },
    "gastos_desejos_alto": {
        "condicao": "gastos_desejos > 0.40 * renda",
        "meta": "Reduza DESEJOS para 30% da renda",
        "acao": "Liste 3 assinaturas para cancelar hoje"
    }
}

DICAS_ESPECIFICAS = {
    "assinaturas": "Some todas assinaturas. Cancele o que você não usou nos últimos 30 dias.",
    "alimentacao_extra": "Ifood custa 3x mais que comida caseira. Cozinhe 2x por semana.",
    "shopping": "Espere 48h antes de comprar. Se ainda quiser, pesquise preço.",
    "transporte_essencial": "Use bicicleta ou ande em trajetos curtos. Economiza saúde e dinheiro.",
    "moradia": "Moradia não deve passar de 35%. Se passou, considere mudar ou negociar aluguel."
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
        return dec
    except Exception as e:
        raise ValueError(f"Valor inválido para {nome_campo}: {e}")

def classificar_gasto(descricao: str) -> Tuple[str, str]:
    """Retorna (categoria_principal, subcategoria)"""
    descricao = descricao.lower().strip()
    
    for grupo, subcategorias in CATEGORIAS.items():
        for subcat, dados in subcategorias.items():
            for palavra in dados.get("palavras_chave", []):
                if palavra in descricao:
                    return (grupo, subcat)
    
    # Se não encontrou, classifica como "OUTROS" dentro de DESEJOS
    return ("DESEJOS", "outros")

def obter_limite_maximo(subcategoria: str) -> float:
    """Retorna o limite máximo (% da renda) para uma subcategoria"""
    for grupo in CATEGORIAS.values():
        if subcategoria in grupo:
            return grupo[subcategoria].get("limite_maximo", 1.0)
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