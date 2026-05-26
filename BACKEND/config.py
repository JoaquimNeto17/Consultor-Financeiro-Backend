# config.py - Configurações do Consultor Financeiro

from decimal import Decimal, getcontext

getcontext().prec = 10

# ==================== CATEGORIAS ====================

CATEGORIAS = {
    "NECESSIDADES": {
        "moradia": {
            "palavras_chave": ["aluguel", "condominio", "condomínio", "iptu", "financiamento", "prestação"],
            "icone": "🏠"
        },
        "alimentacao_basica": {
            "palavras_chave": ["supermercado", "feira", "mercado", "hipermercado", "mercearia"],
            "icone": "🍎"
        },
        "transporte": {
            "palavras_chave": ["ônibus", "onibus", "metro", "trem", "passagem", "gasolina", "uber"],
            "icone": "🚌"
        },
        "saude": {
            "palavras_chave": ["plano saúde", "médico", "dentista", "farmacia", "remédio", "remedio", "exame"],
            "icone": "🏥"
        },
        "educacao": {
            "palavras_chave": ["escola", "faculdade", "curso", "material escolar", "livro"],
            "icone": "📚"
        }
    },
    
    "DESEJOS": {
        "alimentacao_extra": {
            "palavras_chave": ["ifood", "restaurante", "delivery", "lanche", "pizza", "fast food"],
            "icone": "🍕"
        },
        "lazer": {
            "palavras_chave": ["cinema", "teatro", "show", "bar", "festa", "happy hour"],
            "icone": "🎬"
        },
        "assinaturas": {
            "palavras_chave": ["netflix", "spotify", "amazon prime", "disney+", "streaming", "academia"],
            "icone": "📺"
        },
        "shopping": {
            "palavras_chave": ["roupa", "shopping", "loja", "vestuário", "tênis", "tenis"],
            "icone": "🛍️"
        },
        "viagem": {
            "palavras_chave": ["viagem", "hotel", "passagem aérea", "airbnb"],
            "icone": "✈️"
        },
        "outros": {
            "palavras_chave": [],
            "icone": "📦"
        }
    },
    
    "INVESTIMENTO": {
        "economia": {
            "palavras_chave": ["poupança", "investimento", "reserva", "cdb", "tesouro"],
            "icone": "💰"
        },
        "quitar_dividas": {
            "palavras_chave": ["cartão", "parcela", "financiamento", "empréstimo", "dívida", "divida"],
            "icone": "⚡"
        }
    }
}

# ==================== VALIDAÇÕES ====================

VALIDACOES = {
    "renda_minima": Decimal("100.00"),
    "gasto_minimo": Decimal("1.00"),
    "gasto_maximo_individual": Decimal("50000.00")
}

# ==================== DICAS ====================

DICAS_ESPECIFICAS = {
    "assinaturas": "Cancele assinaturas que não usou nos últimos 30 dias.",
    "alimentacao_extra": "Cozinhar em casa economiza até R$ 300 por mês.",
    "shopping": "Espere 48h antes de comprar. Economia média de 30%.",
    "transporte": "Use bicicleta em trajetos curtos.",
    "moradia": "Moradia não deve passar de 35% da renda."
}

# ==================== FUNÇÕES ====================

def validar_valor(valor: float, nome_campo: str) -> Decimal:
    dec = Decimal(str(valor))
    if dec < 0:
        raise ValueError(f"{nome_campo} não pode ser negativo")
    if nome_campo == "renda" and dec < VALIDACOES["renda_minima"]:
        raise ValueError(f"Renda mínima é R$ {VALIDACOES['renda_minima']}")
    return dec

def classificar_gasto(descricao: str):
    descricao = descricao.lower().strip()
    
    for grupo, categorias in CATEGORIAS.items():
        for subcat, dados in categorias.items():
            for palavra in dados.get("palavras_chave", []):
                if palavra in descricao:
                    return (grupo, subcat)
    
    return ("DESEJOS", "outros")

def obter_icone_categoria(grupo: str, subcategoria: str) -> str:
    if grupo in CATEGORIAS and subcategoria in CATEGORIAS[grupo]:
        return CATEGORIAS[grupo][subcategoria].get("icone", "📌")
    return "📌"

def gerar_mensagem_alerta(categoria: str, percentual: float, limite: float) -> str:
    excesso = percentual - limite
    if excesso <= 0:
        return "✅ Dentro do ideal"
    elif excesso <= 0.05:
        return f"⚠️ {excesso*100:.0f}% acima"
    else:
        return f"🔴 {excesso*100:.0f}% acima - Corte urgente!"