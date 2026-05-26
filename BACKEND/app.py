# app.py - Consultor Financeiro Pessoal (Versão Simplificada)

from decimal import Decimal, ROUND_DOWN
from datetime import datetime
from config import (
    validar_valor,
    classificar_gasto,
    obter_icone_categoria,
    gerar_mensagem_alerta,
    CATEGORIAS,
    DICAS_ESPECIFICAS,
    VALIDACOES
)
import json
import os

HISTORICO_FILE = "historico_financeiro.json"

def limpar_tela():
    os.system('cls' if os.name == 'nt' else 'clear')

def formatar_moeda(valor: Decimal) -> str:
    return f"R$ {valor:,.2f}".replace(",", "v").replace(".", ",").replace("v", ".")

def carregar_historico():
    if os.path.exists(HISTORICO_FILE):
        with open(HISTORICO_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def salvar_historico(registro):
    historico = carregar_historico()
    historico.append(registro)
    if len(historico) > 20:
        historico = historico[-20:]
    with open(HISTORICO_FILE, 'w', encoding='utf-8') as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)

def coletar_gastos():
    gastos = []
    print("\n" + "=" * 50)
    print("📝 CADASTRO DE GASTOS")
    print("=" * 50)
    print("\nDigite os gastos. Para terminar, digite 'fim'")
    
    while True:
        nome = input("\n📌 Nome do gasto: ").strip()
        if nome.lower() == "fim":
            if len(gastos) == 0:
                print("⚠️ Adicione pelo menos um gasto!")
                continue
            break
        
        if not nome:
            print("❌ Nome não pode ser vazio!")
            continue
            
        try:
            valor_input = input("💰 Valor (R$): ").strip()
            valor = float(valor_input.replace(",", "."))
            
            if valor <= 0:
                print("❌ Valor deve ser maior que zero!")
                continue
                
            grupo, subcategoria = classificar_gasto(nome)
            icone = obter_icone_categoria(grupo, subcategoria)
            
            gastos.append({
                "nome": nome,
                "valor": Decimal(str(valor)),
                "grupo": grupo,
                "subcategoria": subcategoria,
                "icone": icone
            })
            
            print(f"   ✅ {icone} {grupo} → {subcategoria}")
            
        except ValueError:
            print("❌ Valor inválido! Use números (ex: 99.90)")
            continue
    
    return gastos

def analisar_financas(renda: Decimal, gastos: list):
    totais = {
        "NECESSIDADES": Decimal("0"),
        "DESEJOS": Decimal("0"),
        "INVESTIMENTO": Decimal("0")
    }
    
    detalhes_categorias = {}
    
    for gasto in gastos:
        valor = gasto["valor"]
        grupo = gasto["grupo"]
        subcat = gasto["subcategoria"]
        icone = gasto.get("icone", "📌")
        
        totais[grupo] += valor
        
        chave = subcat
        if chave not in detalhes_categorias:
            detalhes_categorias[chave] = {
                "valor": Decimal("0"),
                "nome_original": gasto["nome"],
                "grupo": grupo,
                "icone": icone
            }
        detalhes_categorias[chave]["valor"] += valor
    
    total_gastos = totais["NECESSIDADES"] + totais["DESEJOS"] + totais["INVESTIMENTO"]
    sobra = renda - total_gastos
    
    percentuais = {
        "necessidades": float(totais["NECESSIDADES"] / renda * 100) if renda > 0 else 0,
        "desejos": float(totais["DESEJOS"] / renda * 100) if renda > 0 else 0,
        "investimento": float(totais["INVESTIMENTO"] / renda * 100) if renda > 0 else 0,
        "sobra": float(sobra / renda * 100) if renda > 0 else 0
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

def exibir_cabecalho():
    print("=" * 50)
    print("💰 CONSULTOR FINANCEIRO PESSOAL")
    print("=" * 50)
    print("\n📊 Metodologia 50/30/20")
    print("   50% Necessidades | 30% Desejos | 20% Investimento")

def exibir_diagnostico(analise):
    print("\n" + "=" * 50)
    print("📊 DIAGNÓSTICO FINANCEIRO")
    print("=" * 50)
    
    print(f"\n💰 Renda: {formatar_moeda(analise['renda'])}")
    print(f"💸 Gastos: {formatar_moeda(analise['total_gastos'])}")
    print(f"📊 Percentual: {analise['percentuais']['necessidades'] + analise['percentuais']['desejos']:.1f}%")
    
    sobra = analise['sobra']
    if sobra >= 0:
        print(f"✅ SOBRA: {formatar_moeda(sobra)} ({analise['percentuais']['sobra']:.1f}%)")
    else:
        print(f"🔴 DÉFICIT: {formatar_moeda(abs(sobra))}")
    
    print("\n" + "-" * 50)
    print("📌 METODOLOGIA 50/30/20")
    print("-" * 50)
    
    grupos = [
        ("NECESSIDADES", 50, "🏠"),
        ("DESEJOS", 30, "🎮"),
        ("INVESTIMENTO", 20, "💰")
    ]
    
    for grupo, ideal, icone in grupos:
        valor = analise['totais'][grupo]
        percentual = (valor / analise['renda'] * 100) if analise['renda'] > 0 else 0
        
        if percentual <= ideal:
            status = "✅ OK"
        elif percentual <= ideal + 10:
            status = "⚠️ ALERTA"
        else:
            status = "🔴 URGENTE"
        
        print(f"\n{icone} {grupo}: {formatar_moeda(valor)} ({percentual:.1f}% / Ideal: {ideal}%)")
        print(f"   Status: {status}")
    
    print("\n" + "-" * 50)
    print("🔍 GASTOS POR CATEGORIA")
    print("-" * 50)
    
    categorias_ordenadas = sorted(
        analise['detalhes_categorias'].items(),
        key=lambda x: x[1]['valor'],
        reverse=True
    )
    
    for i, (categoria, dados) in enumerate(categorias_ordenadas[:5], 1):
        valor = dados['valor']
        percentual = (valor / analise['renda'] * 100) if analise['renda'] > 0 else 0
        icone = dados.get('icone', '📌')
        
        print(f"\n{i}. {icone} {categoria.capitalize()}")
        print(f"   {formatar_moeda(valor)} ({percentual:.1f}%)")
    
    return categorias_ordenadas

def gerar_metas(analise, categorias_ordenadas):
    print("\n" + "=" * 50)
    print("🎯 METAS PERSONALIZADAS")
    print("=" * 50)
    
    renda = analise['renda']
    sobra = analise['sobra']
    totais = analise['totais']
    percentuais = analise['percentuais']
    
    metas = []
    
    # Meta 1: Dívidas
    if totais["INVESTIMENTO"] == 0 and sobra < renda * Decimal("0.05"):
        metas.append({
            "titulo": "🏦 CONSTRUIR RESERVA DE EMERGÊNCIA",
            "descricao": "Você não tem reserva financeira",
            "meta": "Acumular R$ 5.000 em poupança",
            "acao": "Corte DESEJOS e direcione a sobra para poupança"
        })
    elif percentuais['desejos'] > 40:
        metas.append({
            "titulo": "🎮 REDUÇÃO DE DESEJOS",
            "descricao": f"Desejos em {percentuais['desejos']:.0f}% da renda",
            "meta": "Reduzir DESEJOS para 30%",
            "acao": "Corte delivery, assinaturas e compras por impulso"
        })
    else:
        metas.append({
            "titulo": "📈 OTIMIZAÇÃO FINANCEIRA",
            "descricao": "Continue melhorando suas finanças",
            "meta": "Aumentar poupança para 20% da renda",
            "acao": "Invista a sobra em CDB ou Tesouro Selic"
        })
    
    # Meta específica para assinaturas
    for categoria, dados in analise['detalhes_categorias'].items():
        if "assinaturas" in categoria.lower() and dados['valor'] > Decimal("100"):
            metas.append({
                "titulo": "📺 REVISÃO DE ASSINATURAS",
                "descricao": f"Gasto de {formatar_moeda(dados['valor'])} com assinaturas",
                "meta": "Cancelar assinaturas não usadas",
                "acao": "Mantenha apenas o que usou nos últimos 30 dias"
            })
            break
    
    # Exibir metas
    print()
    for i, meta in enumerate(metas, 1):
        print(f"{i}. {meta['titulo']}")
        print(f"   💡 {meta['descricao']}")
        print(f"   🎯 {meta['meta']}")
        print(f"   ✨ Ação: {meta['acao']}\n")
    
    return metas

def exibir_dicas_rapidas(analise, categorias_ordenadas):
    print("=" * 50)
    print("💡 DICAS PARA ECONOMIZAR")
    print("=" * 50)
    
    dicas_mostradas = set()
    
    for categoria, dados in categorias_ordenadas[:3]:
        for palavra_chave, dica in DICAS_ESPECIFICAS.items():
            if palavra_chave in categoria.lower() and palavra_chave not in dicas_mostradas:
                print(f"\n📌 {categoria.capitalize()}: {dica}")
                dicas_mostradas.add(palavra_chave)
                break
    
    print("\n📌 REGRA DE OURO (50/30/20)")
    print("   50% necessidades | 30% desejos | 20% investir")
    print("\n📌 MÉTODO 48 HORAS")
    print("   Espere 48h antes de qualquer compra não planejada")

def exibir_resumo_final(analise):
    print("\n" + "=" * 50)
    print("📋 RESUMO FINAL")
    print("=" * 50)
    
    sobra_percentual = analise['percentuais']['sobra']
    
    if sobra_percentual >= 20:
        print("✅ PARABÉNS! Excelente saúde financeira!")
    elif sobra_percentual >= 10:
        print("👍 BOA! Continue no caminho certo!")
    elif sobra_percentual >= 0:
        print("⚠️ ATENÇÃO! Aumente sua sobra!")
    else:
        print("🔴 URGENTE! Gaste menos do que ganha!")
    
    print("\n📊 PRÓXIMOS PASSOS:")
    print("   1. Refaça esta análise no próximo mês")
    print("   2. Acompanhe seus gastos diariamente")
    print("   3. Estabeleça metas realistas")

def salvar_relatorio(analise, metas):
    registro = {
        "data": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "renda": float(analise['renda']),
        "total_gastos": float(analise['total_gastos']),
        "sobra": float(analise['sobra']),
        "percentual_sobra": analise['percentuais']['sobra'],
        "qtd_gastos": analise['qtd_gastos']
    }
    salvar_historico(registro)
    print(f"\n✅ Relatório salvo em {HISTORICO_FILE}")

def exibir_historico():
    historico = carregar_historico()
    if not historico:
        print("\n📭 Nenhum histórico encontrado.")
        return
    
    print("\n" + "=" * 50)
    print("📜 HISTÓRICO DE ANÁLISES")
    print("=" * 50)
    
    for i, reg in enumerate(reversed(historico[-5:]), 1):
        sobra = reg['sobra']
        if sobra >= 0:
            status = "✅ OK" if sobra >= reg['renda'] * 0.1 else "⚠️"
        else:
            status = "🔴"
        
        print(f"\n{i}. {reg['data']}")
        print(f"   Renda: {formatar_moeda(Decimal(str(reg['renda'])))}")
        print(f"   Sobra: {formatar_moeda(Decimal(str(reg['sobra'])))}")
        print(f"   Status: {status}")

def main():
    limpar_tela()
    exibir_cabecalho()
    
    print("\nOlá! Vou ajudar você a organizar suas finanças.\n")
    
    try:
        # Coletar renda
        while True:
            renda_input = input("💰 Qual sua renda mensal líquida (R$)? ").strip()
            try:
                renda = validar_valor(float(renda_input.replace(",", ".")), "renda")
                break
            except ValueError as e:
                print(f"❌ {e}")
        
        # Coletar gastos
        gastos = coletar_gastos()
        
        # Analisar finanças
        analise = analisar_financas(renda, gastos)
        
        # Exibir resultados
        categorias_ordenadas = exibir_diagnostico(analise)
        metas = gerar_metas(analise, categorias_ordenadas)
        exibir_dicas_rapidas(analise, categorias_ordenadas)
        exibir_resumo_final(analise)
        
        # Salvar
        salvar_relatorio(analise, metas)
        
        # Ver histórico
        print("\n" + "=" * 50)
        ver_historico = input("📜 Ver histórico de análises? (s/n): ").strip().lower()
        if ver_historico == 's':
            exibir_historico()
        
        # Finalizar
        print("\n" + "=" * 50)
        print("✨ CONSULTORIA FINALIZADA!")
        print("💰 Sua liberdade financeira começa hoje!\n")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Consultoria interrompida. Volte sempre!")
    except Exception as e:
        print(f"\n❌ Erro: {e}")

if __name__ == "__main__":
    main()