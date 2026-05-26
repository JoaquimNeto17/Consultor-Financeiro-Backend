# app.py - Consultor Financeiro Pessoal (Aplicação Principal)

from decimal import Decimal, ROUND_DOWN
from datetime import datetime
from config import (
    validar_valor,
    classificar_gasto,
    obter_limite_maximo,
    obter_icone_categoria,
    gerar_mensagem_alerta,
    calcular_status_financeiro,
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

def formatar_numero(valor: float) -> str:
    """Formata número com separador de milhar brasileiro"""
    return f"{valor:,.2f}".replace(",", "v").replace(".", ",").replace("v", ".")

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
    # Mantém apenas últimos 20 registros
    if len(historico) > 20:
        historico = historico[-20:]
    with open(HISTORICO_FILE, 'w', encoding='utf-8') as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)

def coletar_gastos():
    """Coleta gastos do usuário com validação"""
    gastos = []
    print("\n" + "=" * 60)
    print("📝 CADASTRO DE GASTOS")
    print("=" * 60)
    print("\nDigite os gastos um por um.")
    print("Para terminar, digite 'fim' no nome do gasto.")
    print("Dica: A IA vai classificar automaticamente pela descrição!\n")
    
    while True:
        nome = input("📌 Nome do gasto: ").strip()
        if nome.lower() == "fim":
            if len(gastos) == 0:
                print("⚠️ Você precisa adicionar pelo menos um gasto!\n")
                continue
            break
        
        if not nome:
            print("❌ Nome do gasto não pode ficar vazio!\n")
            continue
            
        try:
            valor_input = input("💰 Valor (R$): ").strip()
            # Tratar vírgula como separador decimal
            valor = float(valor_input.replace(",", "."))
            
            # Validações de segurança
            if valor <= 0:
                print("❌ Valor deve ser maior que zero!\n")
                continue
                
            if valor > VALIDACOES["gasto_maximo_individual"]:
                print(f"❌ Valor muito alto! Máximo R$ {VALIDACOES['gasto_maximo_individual']:,.2f}\n")
                continue
                
            # Classificar automaticamente
            grupo, subcategoria = classificar_gasto(nome)
            icone = obter_icone_categoria(grupo, subcategoria)
            
            gastos.append({
                "nome": nome,
                "valor": Decimal(str(valor)),
                "grupo": grupo,
                "subcategoria": subcategoria,
                "icone": icone
            })
            
            print(f"   ✅ Classificado como: {icone} {grupo} → {subcategoria}\n")
            
        except ValueError:
            print("❌ Valor inválido! Use números (ex: 99.90 ou 99,90)\n")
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
        icone = gasto.get("icone", "📌")
        
        # Soma ao grupo
        totais[grupo] += valor
        
        # Detalhamento por subcategoria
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
    
    # Calcular percentuais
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
    """Exibe cabeçalho do programa"""
    print("=" * 60)
    print("💰 CONSULTOR FINANCEIRO PESSOAL - IA PROFISSIONAL")
    print("=" * 60)
    print("\n📊 Metodologia 50/30/20")
    print("   • 50% Necessidades (moradia, alimentação, saúde)")
    print("   • 30% Desejos (lazer, assinaturas, compras)")
    print("   • 20% Investimento (economia, quitar dívidas)")
    print("\n" + "-" * 60)

def exibir_diagnostico(analise):
    """Exibe diagnóstico formatado"""
    
    print("\n" + "=" * 60)
    print("📊 DIAGNÓSTICO FINANCEIRO")
    print("=" * 60)
    
    # Resumo geral
    print(f"\n💰 Renda mensal: {formatar_moeda(analise['renda'])}")
    print(f"💸 Total gasto: {formatar_moeda(analise['total_gastos'])}")
    print(f"📊 Percentual gasto: {analise['percentuais']['necessidades'] + analise['percentuais']['desejos']:.1f}% da renda")
    print(f"🔢 Quantidade de gastos: {analise['qtd_gastos']}")
    
    # Situação da sobra
    sobra = analise['sobra']
    status = calcular_status_financeiro(analise['percentuais']['sobra'])
    
    print(f"\n{status['cor']} SOBRA: {formatar_moeda(sobra)} ({analise['percentuais']['sobra']:.1f}% da renda)")
    print(f"   {status['mensagem']}")
    
    if sobra < 0:
        print(f"   ⚠️ Déficit de {formatar_moeda(abs(sobra))} por mês")
        print("   🚨 AÇÃO IMEDIATA: Corte todos os gastos não essenciais!")
    elif sobra < analise['renda'] * Decimal("0.1"):
        print("   🟡 Meta: Aumentar sobra para pelo menos 10% da renda")
    
    # Detalhamento por grupo (50/30/20)
    print("\n" + "-" * 60)
    print("📌 METODOLOGIA 50/30/20 - ANÁLISE")
    print("-" * 60)
    
    grupos_info = [
        {"nome": "NECESSIDADES", "ideal": 50, "icone": "🏠"},
        {"nome": "DESEJOS", "ideal": 30, "icone": "🎮"},
        {"nome": "INVESTIMENTO", "ideal": 20, "icone": "💰"}
    ]
    
    for grupo_info in grupos_info:
        grupo = grupo_info["nome"]
        valor = analise['totais'][grupo]
        percentual_real = (valor / analise['renda'] * 100) if analise['renda'] > 0 else 0
        ideal = grupo_info["ideal"]
        diferenca = percentual_real - ideal
        
        if percentual_real <= ideal:
            status_icon = "✅"
            status_text = "OK"
        elif percentual_real <= ideal + 10:
            status_icon = "⚠️"
            status_text = f"{diferenca:.0f}% acima"
        else:
            status_icon = "🔴"
            status_text = f"{diferenca:.0f}% acima - URGENTE"
        
        barra = "█" * int(percentual_real / 2) + "░" * (50 - int(percentual_real / 2))
        print(f"\n{status_icon} {grupo_info['icone']} {grupo}:")
        print(f"   Valor: {formatar_moeda(valor)} ({percentual_real:.1f}% / Ideal: {ideal}%)")
        print(f"   Status: {status_text}")
        print(f"   [{barra[:40]}]")
    
    # Detalhamento por categoria
    print("\n" + "-" * 60)
    print("🔍 TOP GASTOS POR CATEGORIA")
    print("-" * 60)
    
    # Ordenar por valor (maior para menor)
    categorias_ordenadas = sorted(
        analise['detalhes_categorias'].items(),
        key=lambda x: x[1]['valor'],
        reverse=True
    )
    
    for i, (categoria, dados) in enumerate(categorias_ordenadas[:8], 1):  # Top 8
        valor = dados['valor']
        percentual = (valor / analise['renda'] * 100) if analise['renda'] > 0 else 0
        icone = dados.get('icone', '📌')
        grupo = dados['grupo']
        
        # Indicador de alerta
        limite = obter_limite_maximo(grupo, categoria)
        alerta = gerar_mensagem_alerta(categoria, percentual / 100, limite)
        
        print(f"\n{i}. {icone} {categoria.capitalize()}")
        print(f"   {formatar_moeda(valor)} ({percentual:.1f}% da renda)")
        print(f"   {alerta}")
        print(f"   Ex: {dados['nome_original'][:40]}")
    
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
    percentuais = analise['percentuais']
    
    # 1. Verificar situação crítica: endividamento
    dividas = totais.get("INVESTIMENTO", Decimal("0"))
    if "quitar_dividas" in str(categorias_ordenadas):
        for cat, dados in analise['detalhes_categorias'].items():
            if "dividas" in cat.lower() or "cartão" in cat.lower():
                dividas = dados['valor']
                break
    
    if dividas > renda * Decimal("0.3"):
        metas.append({
            "titulo": "🚨 EMERGÊNCIA ABSOLUTA",
            "prioridade": "CRÍTICA",
            "prazo": "Imediato",
            "descricao": "Você está com dívidas acima de 30% da renda",
            "meta": "Pare TODOS os gastos com DESEJOS agora",
            "acao": f"Use 100% da sua sobra ({formatar_moeda(sobra if sobra > 0 else Decimal('0'))}) para pagar dívidas",
            "economia_mensal": dividas * Decimal("0.2")
        })
    elif totais["INVESTIMENTO"] == 0 and sobra < renda * Decimal("0.05"):
        metas.append({
            "titulo": "🏦 CONSTRUIR RESERVA DE EMERGÊNCIA",
            "prioridade": "ALTA",
            "prazo": "6 meses",
            "descricao": "Você não tem reserva financeira",
            "meta": "Acumular R$ 5.000,00 em poupança",
            "acao": "Corte DESEJOS e direcione a sobra para poupança",
            "economia_mensal": max(Decimal("100"), sobra)
        })
    elif percentuais['desejos'] > 40:
        meta_valor = totais["DESEJOS"] * Decimal("0.3")
        metas.append({
            "titulo": "🎮 REDUÇÃO DRÁSTICA DE DESEJOS",
            "prioridade": "ALTA",
            "prazo": "30 dias",
            "descricao": f"Desejos estão em {percentuais['desejos']:.0f}% da renda (ideal: 30%)",
            "meta": f"Reduzir gastos com DESEJOS em 30%",
            "acao": "Corte delivery, assinaturas e compras por impulso",
            "economia_mensal": meta_valor
        })
    elif percentuais['desejos'] > 35:
        meta_valor = totais["DESEJOS"] * Decimal("0.2")
        metas.append({
            "titulo": "🎯 CONTROLE DE DESEJOS",
            "prioridade": "MÉDIA",
            "prazo": "45 dias",
            "descricao": f"Desejos em {percentuais['desejos']:.0f}% da renda",
            "meta": f"Reduzir gastos com DESEJOS em 20%",
            "acao": "Diminua delivery e revise assinaturas",
            "economia_mensal": meta_valor
        })
    
    # Meta específica para assinaturas
    for categoria, dados in analise['detalhes_categorias'].items():
        if "assinaturas" in categoria.lower():
            valor_assinaturas = dados['valor']
            if valor_assinaturas > Decimal("100"):
                metas.append({
                    "titulo": "📺 REVISÃO DE ASSINATURAS",
                    "prioridade": "MÉDIA",
                    "prazo": "7 dias",
                    "descricao": f"Você gasta {formatar_moeda(valor_assinaturas)} com assinaturas",
                    "meta": "Cancelar assinaturas não utilizadas",
                    "acao": "Liste suas assinaturas. Mantenha apenas o que usou nos últimos 30 dias",
                    "economia_mensal": min(valor_assinaturas * Decimal("0.4"), Decimal("150"))
                })
                break
    
    # Meta para alimentação extra (Ifood/delivery)
    for categoria, dados in analise['detalhes_categorias'].items():
        if "alimentacao_extra" in categoria.lower() or "delivery" in categoria.lower():
            valor_comida = dados['valor']
            if valor_comida > Decimal("300"):
                metas.append({
                    "titulo": "🍝 REDUÇÃO DE DELIVERY/IFOOD",
                    "prioridade": "MÉDIA",
                    "prazo": "30 dias",
                    "descricao": f"Gastos elevados com comida fora: {formatar_moeda(valor_comida)}",
                    "meta": "Cozinhar mais em casa",
                    "acao": "Substitua 3 delivery por semana por comida caseira",
                    "economia_mensal": valor_comida * Decimal("0.3")
                })
                break
    
    # Meta para moradia se estiver alta
    for categoria, dados in analise['detalhes_categorias'].items():
        if "moradia" in categoria.lower():
            valor_moradia = dados['valor']
            percentual_moradia = float(valor_moradia / renda * 100)
            if percentual_moradia > 35:
                metas.append({
                    "titulo": "🏠 OTIMIZAÇÃO DE MORADIA",
                    "prioridade": "ALTA",
                    "prazo": "3 meses",
                    "descricao": f"Moradia consome {percentual_moradia:.0f}% da renda (ideal: até 35%)",
                    "meta": "Reduzir gasto com moradia",
                    "acao": "Negocie aluguel ou considere mudança para local mais barato",
                    "economia_mensal": valor_moradia * Decimal("0.1")
                })
                break
    
    # Meta padrão (se não houver nenhuma urgência específica)
    if not metas:
        metas.append({
            "titulo": "📈 OTIMIZAÇÃO FINANCEIRA",
            "prioridade": "NORMAL",
            "prazo": "3 meses",
            "descricao": "Você está no caminho certo, mas pode melhorar",
            "meta": "Aumentar poupança para 25% da renda",
            "acao": "Invista a sobra em CDB ou Tesouro Selic (mais rentável que poupança)",
            "economia_mensal": sobra if sobra > 0 else Decimal("100")
        })
    
    # Exibir metas
    print()
    for i, meta in enumerate(metas, 1):
        # Badge de prioridade
        prioridade_badge = {
            "CRÍTICA": "🔴",
            "ALTA": "🟠",
            "MÉDIA": "🟡",
            "NORMAL": "🟢"
        }.get(meta['prioridade'], "📌")
        
        print(f"{prioridade_badge} META {i}: {meta['titulo']}")
        print(f"   📊 Prioridade: {meta['prioridade']}")
        print(f"   📅 Prazo: {meta['prazo']}")
        print(f"   💡 {meta['descricao']}")
        print(f"   🎯 {meta['meta']}")
        print(f"   ✨ Ação: {meta['acao']}")
        if meta.get('economia_mensal'):
            print(f"   💰 Economia potencial: {formatar_moeda(meta['economia_mensal'])}/mês")
        print()
    
    return metas

def exibir_dicas_rapidas(analise, categorias_ordenadas):
    """Exibe dicas rápidas específicas"""
    
    print("=" * 60)
    print("💡 DICAS INTELIGENTES PARA ECONOMIZAR")
    print("=" * 60)
    
    dicas_mostradas = set()
    
    # Mostrar dicas baseadas nas categorias de maior gasto
    for categoria, dados in categorias_ordenadas[:5]:  # Top 5 categorias
        for palavra_chave, dica in DICAS_ESPECIFICAS.items():
            if palavra_chave in categoria.lower() and palavra_chave not in dicas_mostradas:
                icone = dados.get('icone', '📌')
                print(f"\n{icone} {categoria.capitalize()}")
                print(f"   → {dica}")
                dicas_mostradas.add(palavra_chave)
                break
    
    # Dicas extras sempre mostradas
    print("\n📌 REGRA DE OURO (50/30/20)")
    print("   → 50% para necessidades, 30% para desejos, 20% para investir/pagar dívidas")
    
    print("\n📌 MÉTODO 48 HORAS")
    print("   → Espere 48h antes de qualquer compra não planejada")
    
    print("\n📌 A FORMAÇÃO DE PREÇO")
    print("   → Pergunte: 'Isso é um NEED ou um WANT?' antes de comprar")

def exibir_resumo_final(analise):
    """Exibe resumo final com recomendações"""
    
    print("\n" + "=" * 60)
    print("📋 RESUMO EXECUTIVO")
    print("=" * 60)
    
    sobra_percentual = analise['percentuais']['sobra']
    
    if sobra_percentual >= 20:
        print("✅ PARABÉNS! Você está com uma saúde financeira EXCELENTE!")
        print("   Continue assim e considere investir a sobra em:")
        print("   • Reserva de emergência (6 meses de custos)")
        print("   • CDB com liquidez diária")
        print("   • Tesouro Selic")
    elif sobra_percentual >= 10:
        print("👍 BOA! Você está no caminho certo.")
        print("   Próximo passo: Aumentar a sobra para 20% da renda")
    elif sobra_percentual >= 0:
        print("⚠️ ATENÇÃO! Sua sobra está baixa.")
        print("   Recomendações:")
        print("   • Corte 1 delivery por semana")
        print("   • Reveja assinaturas")
        print("   • Evite compras por impulso")
    else:
        print("🔴 URGENTE! Você está gastando mais do que ganha.")
        print("   Ações IMEDIATAS necessárias:")
        print("   • Liste todos os gastos supérfluos e CORTE AGORA")
        print("   • Negocie dívidas")
        print("   • Busque renda extra temporária")
    
    print("\n📊 PRÓXIMOS PASSOS:")
    print("   1. Refaça esta análise no próximo mês")
    print("   2. Acompanhe seus gastos diariamente")
    print("   3. Use aplicativos de controle financeiro")
    print("   4. Estabeleça metas realistas")

def salvar_relatorio_completo(analise, metas):
    """Salva relatório completo no histórico"""
    
    registro = {
        "data": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "data_formatada": datetime.now().strftime("%d/%m/%Y às %H:%M"),
        "renda": float(analise['renda']),
        "total_gastos": float(analise['total_gastos']),
        "sobra": float(analise['sobra']),
        "percentual_sobra": float(analise['percentuais']['sobra']),
        "percentual_necessidades": analise['percentuais']['necessidades'],
        "percentual_desejos": analise['percentuais']['desejos'],
        "percentual_investimento": analise['percentuais']['investimento'],
        "metas_geradas": len(metas),
        "qtd_gastos": analise['qtd_gastos'],
        "status_financeiro": calcular_status_financeiro(analise['percentuais']['sobra'])['status']
    }
    
    salvar_historico(registro)
    
    print("\n" + "=" * 60)
    print("💾 RELATÓRIO SALVO")
    print("=" * 60)
    print(f"✅ Análise salva com sucesso!")
    print(f"📁 Arquivo: {HISTORICO_FILE}")
    print(f"📅 Data/Hora: {registro['data_formatada']}")
    print(f"📊 Status: {registro['status_financeiro']}")

def exibir_historico():
    """Mostra histórico das últimas análises"""
    
    historico = carregar_historico()
    if not historico:
        print("\n📭 Nenhum histórico encontrado ainda.")
        print("   Faça sua primeira análise para começar a acompanhar!")
        return
    
    print("\n" + "=" * 60)
    print("📜 HISTÓRICO DE ANÁLISES")
    print("=" * 60)
    
    # Mostrar últimas 10 análises
    for i, reg in enumerate(reversed(historico[-10:]), 1):
        status_icon = {
            "CRÍTICO": "🔴",
            "ATENÇÃO": "🟠",
            "ALERTA": "🟡",
            "BOM": "🟢",
            "EXCELENTE": "💎"
        }.get(reg['status_financeiro'], "📌")
        
        print(f"\n{i}. {status_icon} {reg['data_formatada']}")
        print(f"   Renda: {formatar_moeda(Decimal(str(reg['renda'])))}")
        print(f"   Gastos: {formatar_moeda(Decimal(str(reg['total_gastos'])))}")
        print(f"   Sobra: {formatar_moeda(Decimal(str(reg['sobra'])))} ({reg['percentual_sobra']:.1f}%)")
        print(f"   50/30/20: {reg['percentual_necessidades']:.0f}/{reg['percentual_desejos']:.0f}/{reg['percentual_investimento']:.0f}")
        print(f"   Metas: {reg['metas_geradas']} | Gastos: {reg['qtd_gastos']}")
    
    print("\n" + "-" * 60)
    print("💡 Dica: Compare sua evolução mês a mês!")

def main():
    """Função principal do Consultor Financeiro"""
    
    limpar_tela()
    exibir_cabecalho()
    
    print("\nOlá! 👋 Vou te ajudar a organizar suas finanças pessoais.")
    print("A IA vai classificar seus gastos e gerar metas personalizadas.\n")
    
    try:
        # Coletar renda com validação rigorosa
        while True:
            renda_input = input("💰 Qual sua renda mensal líquida (R$)? ").strip()
            try:
                renda = validar_valor(float(renda_input.replace(",", ".")), "renda")
                break
            except ValueError as e:
                print(f"❌ {e}")
                print("   Digite um valor válido maior que R$ 100,00\n")
        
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
        
        # Exibir resumo final
        exibir_resumo_final(analise)
        
        # Salvar relatório
        salvar_relatorio_completo(analise, metas)
        
        # Perguntar se quer ver histórico
        print("\n" + "=" * 60)
        ver_historico = input("📜 Ver histórico de análises anteriores? (s/n): ").strip().lower()
        if ver_historico == 's':
            exibir_historico()
        
        # Perguntar se quer exportar relatório
        print("\n" + "=" * 60)
        exportar = input("💾 Exportar relatório para arquivo de texto? (s/n): ").strip().lower()
        if exportar == 's':
            nome_arquivo = f"relatorio_financeiro_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(nome_arquivo, 'w', encoding='utf-8') as f:
                f.write("=" * 60 + "\n")
                f.write("RELATÓRIO FINANCEIRO PESSOAL\n")
                f.write("=" * 60 + "\n")
                f.write(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
                f.write(f"Renda: {formatar_moeda(analise['renda'])}\n")
                f.write(f"Total Gastos: {formatar_moeda(analise['total_gastos'])}\n")
                f.write(f"Sobra: {formatar_moeda(analise['sobra'])}\n")
                f.write(f"Status: {calcular_status_financeiro(analise['percentuais']['sobra'])['status']}\n")
            print(f"✅ Relatório exportado: {nome_arquivo}")
        
        # Finalizar
        print("\n" + "=" * 60)
        print("✨ CONSULTORIA FINALIZADA COM SUCESSO")
        print("=" * 60)
        print("\n📌 Lembre-se:")
        print("   • Pequenas mudanças diárias geram grandes resultados")
        print("   • Controle financeiro é hábito, não talento")
        print("   • Use o app novamente no próximo mês")
        print("\n💰 Sua liberdade financeira começa hoje!\n")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Consultoria interrompida pelo usuário.")
        print("   Volte sempre quando precisar organizar suas finanças!")
    except Exception as e:
        print(f"\n❌ Erro inesperado: {e}")
        print("   Por favor, reinicie o programa.")
        print("   Se o erro persistir, verifique sua conexão e tente novamente.")

if __name__ == "__main__":
    main()