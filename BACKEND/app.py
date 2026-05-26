# app.py - Consultor Financeiro Pessoal (Versão Profissional)

from decimal import Decimal, ROUND_DOWN
from datetime import datetime
from config import (
    validar_valor, 
    classificar_gasto, 
    obter_limite_maximo,
    gerar_mensagem_alerta,
    CATEGORIAS,
    METAS_URGENTES,
    DICAS_ESPECIFICAS,
    VALIDACOES
)
import json
import os

# Arquivo para salvar histórico
HISTORICO_FILE = "historico_financeiro.json"

def limpar_tela():
    """Limpa o terminal"""
    os.system('cls' if os.name == 'nt' else 'clear')

def formatar_moeda(valor: Decimal) -> str:
    """Formata valor para moeda brasileira"""
    return f"R$ {valor:,.2f}".replace(",", "v").replace(".", ",").replace("v", ".")

def carregar_historico():
    """Carrega histórico anterior"""
    if os.path.exists(HISTORICO_FILE):
        with open(HISTORICO_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def salvar_historico(registro):
    """Salva análise no histórico"""
    historico = carregar_historico()
    historico.append(registro)
    # Mantém apenas últimos 12 registros
    if len(historico) > 12:
        historico = historico[-12:]
    with open(HISTORICO_FILE, 'w', encoding='utf-8') as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)

def coletar_gastos():
    """Coleta gastos do usuário com validação"""
    gastos = []
    print("\n📝 CADASTRO DE GASTOS")
    print("=" * 50)
    print("Digite os gastos um por um.")
    print("Para terminar, digite 'fim' no nome do gasto.\n")
    
    while True:
        nome = input("Nome do gasto: ").strip()
        if nome.lower() == "fim":
            if len(gastos) == 0:
                print("⚠️ Você precisa adicionar pelo menos um gasto!")
                continue
            break
        
        if not nome:
            print("❌ Nome do gasto não pode ficar vazio!")
            continue
            
        try:
            valor_input = input("Valor (R$): ").strip()
            valor = float(valor_input.replace(",", "."))
            
            # Validações de segurança
            if valor <= 0:
                print("❌ Valor deve ser maior que zero!")
                continue
                
            if valor > VALIDACOES["gasto_maximo_individual"]:
                print(f"❌ Valor muito alto! Máximo R$ {VALIDACOES['gasto_maximo_individual']:,.2f}")
                continue
                
            # Classificar automaticamente
            grupo, subcategoria = classificar_gasto(nome)
            
            gastos.append({
                "nome": nome,
                "valor": Decimal(str(valor)),
                "grupo": grupo,
                "subcategoria": subcategoria
            })
            
            print(f"   ✅ Classificado como: {grupo} > {subcategoria}\n")
            
        except ValueError:
            print("❌ Valor inválido! Use números (ex: 99.90 ou 99,90)")
            continue
    
    return gastos

def analisar_financas(renda: Decimal, gastos: list):
    """Analisa finanças e gera diagnóstico completo"""
    
    # Inicializar totais
    totais = {
        "NECESSIDADES": Decimal("0"),
        "DESEJOS": Decimal("0"),
        "INVESTIMENTO": Decimal("0")
    }
    
    detalhes_categorias = {}
    
    # Processar gastos
    for gasto in gastos:
        valor = gasto["valor"]
        grupo = gasto["grupo"]
        subcat = gasto["subcategoria"]
        
        # Soma ao grupo
        totais[grupo] += valor
        
        # Detalhamento por subcategoria
        chave = f"{grupo} > {subcat}"
        if chave not in detalhes_categorias:
            detalhes_categorias[chave] = {
                "valor": Decimal("0"),
                "nome_original": gasto["nome"]
            }
        detalhes_categorias[chave]["valor"] += valor
    
    total_gastos = totais["NECESSIDADES"] + totais["DESEJOS"] + totais["INVESTIMENTO"]
    sobra = renda - total_gastos
    
    # Calcular percentuais
    percentuais = {
        "necessidades": (totais["NECESSIDADES"] / renda * 100) if renda > 0 else 0,
        "desejos": (totais["DESEJOS"] / renda * 100) if renda > 0 else 0,
        "investimento": (totais["INVESTIMENTO"] / renda * 100) if renda > 0 else 0,
        "sobra": (sobra / renda * 100) if renda > 0 else 0
    }
    
    return {
        "renda": renda,
        "totais": totais,
        "total_gastos": total_gastos,
        "sobra": sobra,
        "percentuais": percentuais,
        "detalhes_categorias": detalhes_categorias,
        "qtd_gastos": len(gastos)
    }

def exibir_diagnostico(analise):
    """Exibe diagnóstico formatado"""
    
    print("\n" + "=" * 60)
    print("📊 DIAGNÓSTICO FINANCEIRO")
    print("=" * 60)
    
    # Resumo geral
    print(f"\n💰 Renda mensal: {formatar_moeda(analise['renda'])}")
    print(f"💸 Total gasto: {formatar_moeda(analise['total_gastos'])}")
    print(f"📊 Percentual gasto: {analise['percentuais']['necessidades'] + analise['percentuais']['desejos']:.1f}% da renda")
    
    # Situação da sobra
    sobra = analise['sobra']
    print(f"\n💵 SOBRA: {formatar_moeda(sobra)} ({analise['percentuais']['sobra']:.1f}% da renda)")
    
    if sobra < 0:
        print("🔴 CRÍTICO: Você está gastando MAIS do que ganha!")
        print(f"   Déficit de {formatar_moeda(abs(sobra))} por mês")
    elif sobra == 0:
        print("🟠 ALERTA: Você gasta tudo o que ganha. Sem reserva para emergências.")
    elif sobra < analise['renda'] * Decimal("0.1"):
        print("🟡 ATENÇÃO: Sobra abaixo de 10% da renda. Poupe mais.")
    elif sobra >= analise['renda'] * Decimal("0.2"):
        print("✅ OTIMO! Você poupa 20% ou mais da renda.")
    else:
        print("🟢 Bom caminho, mas pode melhorar a poupança.")
    
    # Detalhamento por grupo (50/30/20)
    print("\n" + "-" * 60)
    print("📌 METODOLOGIA 50/30/20")
    print("-" * 60)
    
    grupos = ["NECESSIDADES", "DESEJOS", "INVESTIMENTO"]
    ideais = {"NECESSIDADES": 50, "DESEJOS": 30, "INVESTIMENTO": 20}
    
    for grupo in grupos:
        valor = analise['totais'][grupo]
        percentual_real = (valor / analise['renda'] * 100) if analise['renda'] > 0 else 0
        ideal = ideais[grupo]
        
        if percentual_real <= ideal:
            status = "✅"
        elif percentual_real <= ideal + 10:
            status = "⚠️"
        else:
            status = "🔴"
        
        print(f"{status} {grupo}: {formatar_moeda(valor)} ({percentual_real:.1f}%) - Ideal: {ideal}%")
    
    # Detalhamento por categoria
    print("\n" + "-" * 60)
    print("🔍 DETALHAMENTO POR CATEGORIA")
    print("-" * 60)
    
    # Ordenar por valor (maior para menor)
    categorias_ordenadas = sorted(
        analise['detalhes_categorias'].items(),
        key=lambda x: x[1]['valor'],
        reverse=True
    )
    
    for i, (categoria, dados) in enumerate(categorias_ordenadas[:10], 1):  # Top 10
        valor = dados['valor']
        percentual = (valor / analise['renda'] * 100) if analise['renda'] > 0 else 0
        print(f"{i}. {categoria}")
        print(f"   {formatar_moeda(valor)} ({percentual:.1f}%) - Ex: {dados['nome_original']}")
    
    return categorias_ordenadas

def gerar_metas(analise, categorias_ordenadas):
    """Gera metas personalizadas baseadas na análise"""
    
    print("\n" + "=" * 60)
    print("🎯 METAS PERSONALIZADAS DA IA")
    print("=" * 60)
    
    metas = []
    renda = analise['renda']
    sobra = analise['sobra']
    totais = analise['totais']
    
    # VERIFICAR URGÊNCIAS PRIORITÁRIAS
    dividas = totais.get("INVESTIMENTO > quitar_dividas", Decimal("0"))
    
    # Meta 1: Endividamento
    if dividas > renda * Decimal("0.3"):
        metas.append({
            "titulo": "🚨 EMERGÊNCIA: ENDIVIDAMENTO GRAVE",
            "prazo": "Imediato",
            "meta": "Pare TODOS os gastos com DESEJOS agora",
            "acao": f"Use 100% da sua sobra ({formatar_moeda(sobra if sobra > 0 else Decimal('0'))}) para pagar dívidas",
            "economia_mensal": dividas * Decimal("0.2")
        })
    
    # Meta 2: Sem reserva
    elif totais["INVESTIMENTO"] == 0 and sobra < renda * Decimal("0.05"):
        metas.append({
            "titulo": "🏦 CONSTRUIR RESERVA DE EMERGÊNCIA",
            "prazo": "6 meses",
            "meta": "Acumular R$ 5.000,00 em poupança",
            "acao": "Corte qualquer DESEJO não essencial e poupe a sobra",
            "economia_mensal": max(Decimal("100"), sobra)
        })
    
    # Meta 3: Desejos acima do ideal
    percentual_desejos = (totais["DESEJOS"] / renda * 100) if renda > 0 else 0
    if percentual_desejos > 35:
        meta_valor = totais["DESEJOS"] * Decimal("0.25")
        metas.append({
            "titulo": "🎮 REDUÇÃO DE DESEJOS",
            "prazo": "30 dias",
            "meta": f"Reduzir gastos com DESEJOS em 25%",
            "acao": f"Economize {formatar_moeda(meta_valor)} cortando: delivery, assinaturas e compras por impulso",
            "economia_mensal": meta_valor
        })
    
    # Meta 4: Assinaturas (se detectado)
    for categoria in categorias_ordenadas:
        if "assinaturas" in categoria[0].lower():
            valor_assinaturas = categoria[1]['valor']
            if valor_assinaturas > Decimal("100"):
                metas.append({
                    "titulo": "📺 REVISÃO DE ASSINATURAS",
                    "prazo": "7 dias",
                    "meta": "Cancelar assinaturas não utilizadas",
                    "acao": f"Liste suas assinaturas. Mantenha apenas as que usou nos últimos 30 dias",
                    "economia_mensal": min(valor_assinaturas * Decimal("0.4"), Decimal("150"))
                })
                break
    
    # Meta 5: Ifood/restaurante excessivo
    for categoria in categorias_ordenadas:
        if "alimentacao_extra" in categoria[0].lower() or "delivery" in categoria[0].lower():
            valor_comida_fora = categoria[1]['valor']
            if valor_comida_fora > Decimal("300"):
                metas.append({
                    "titulo": "🍝 REDUÇÃO DE DELIVERY",
                    "prazo": "30 dias",
                    "meta": "Cozinhar mais em casa",
                    "acao": "Substitua 3 delivery por semana por comida caseira",
                    "economia_mensal": valor_comida_fora * Decimal("0.3")
                })
                break
    
    # Meta padrão (se não houver nenhuma urgência)
    if not metas:
        metas.append({
            "titulo": "📈 OTIMIZAÇÃO FINANCEIRA",
            "prazo": "3 meses",
            "meta": "Aumentar poupança para 25% da renda",
            "acao": "Invista a sobra em CDB ou Tesouro Selic",
            "economia_mensal": sobra
        })
    
    # Exibir metas
    for i, meta in enumerate(metas, 1):
        print(f"\n🎯 META {i}: {meta['titulo']}")
        print(f"   📅 Prazo: {meta['prazo']}")
        print(f"   💡 {meta['meta']}")
        print(f"   ✨ Ação: {meta['acao']}")
        if meta.get('economia_mensal'):
            print(f"   💰 Economia potencial: {formatar_moeda(meta['economia_mensal'])}/mês")
    
    return metas

def exibir_dicas_rapidas(analise, categorias_ordenadas):
    """Exibe dicas rápidas específicas"""
    
    print("\n" + "=" * 60)
    print("💡 DICAS RÁPIDAS")
    print("=" * 60)
    
    dicas_mostradas = set()
    
    for categoria, dados in categorias_ordenadas[:5]:  # Top 5 categorias
        for palavra_chave, dica in DICAS_ESPECIFICAS.items():
            if palavra_chave in categoria.lower() and palavra_chave not in dicas_mostradas:
                print(f"\n📌 {categoria}")
                print(f"   → {dica}")
                dicas_mostradas.add(palavra_chave)
                break
    
    # Dica extra sempre mostrada
    print(f"\n📌 REGRA DE OURO")
    print(f"   → Sempre pague suas dívidas primeiro, depois poupe 20%, e só então gaste com desejos.")

def salvar_relatorio(analise, metas):
    """Salva relatório no histórico"""
    
    registro = {
        "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "renda": float(analise['renda']),
        "total_gastos": float(analise['total_gastos']),
        "sobra": float(analise['sobra']),
        "percentual_sobra": float(analise['percentuais']['sobra']),
        "metas_geradas": len(metas),
        "qtd_gastos": analise['qtd_gastos']
    }
    
    salvar_historico(registro)
    
    print("\n" + "=" * 60)
    print("💾 RELATÓRIO SALVO")
    print("=" * 60)
    print(f"✅ Análise salva no histórico ({HISTORICO_FILE})")
    print(f"📅 Data: {registro['data']}")

def exibir_historico():
    """Mostra histórico das últimas análises"""
    
    historico = carregar_historico()
    if not historico:
        print("\n📭 Nenhum histórico encontrado ainda.")
        return
    
    print("\n" + "=" * 60)
    print("📜 HISTÓRICO DE ANÁLISES")
    print("=" * 60)
    
    for i, reg in enumerate(reversed(historico[-6:]), 1):  # Últimas 6
        print(f"\n{i}. {reg['data']}")
        print(f"   Renda: R$ {reg['renda']:,.2f}")
        print(f"   Gastos: R$ {reg['total_gastos']:,.2f}")
        print(f"   Sobra: R$ {reg['sobra']:,.2f} ({reg['percentual_sobra']:.1f}%)")
        print(f"   Metas geradas: {reg['metas_geradas']}")

def main():
    """Função principal do Consultor Financeiro"""
    
    limpar_tela()
    
    print("=" * 60)
    print("💰 CONSULTOR FINANCEIRO PESSOAL - IA PROFISSIONAL")
    print("=" * 60)
    print("\nOlá! Vou te ajudar a organizar suas finanças.")
    print("Baseado na metodologia 50/30/20 (Necessidades/Desejos/Investimento)\n")
    
    try:
        # Coletar renda com validação rigorosa
        while True:
            renda_input = input("💰 Qual sua renda mensal líquida (R$)? ").strip()
            try:
                renda = validar_valor(float(renda_input.replace(",", ".")), "renda")
                break
            except ValueError as e:
                print(f"❌ {e}")
                print("   Digite um valor válido maior que R$ 100,00")
        
        # Coletar gastos
        gastos = coletar_gastos()
        
        # Analisar finanças
        analise = analisar_financas(renda, gastos)
        
        # Exibir diagnóstico
        categorias_ordenadas = exibir_diagnostico(analise)
        
        # Gerar e exibir metas
        metas = gerar_metas(analise, categorias_ordenadas)
        
        # Exibir dicas rápidas
        exibir_dicas_rapidas(analise, categorias_ordenadas)
        
        # Salvar relatório
        salvar_relatorio(analise, metas)
        
        # Perguntar se quer ver histórico
        print("\n" + "=" * 60)
        ver_historico = input("📜 Ver histórico de análises anteriores? (s/n): ").strip().lower()
        if ver_historico == 's':
            exibir_historico()
        
        # Finalizar
        print("\n" + "=" * 60)
        print("✨ CONSULTORIA FINALIZADA")
        print("=" * 60)
        print("\nLembre-se: Pequenas mudanças geram grandes resultados!")
        print("Use o app novamente no próximo mês para acompanhar sua evolução.\n")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Consultoria interrompida pelo usuário.")
    except Exception as e:
        print(f"\n❌ Erro inesperado: {e}")
        print("   Por favor, reinicie o programa.")

if __name__ == "__main__":
    main()