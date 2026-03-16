import streamlit as st
import json
import os
from datetime import datetime

# --- CONFIGURAÇÕES DE PÁGINA ---
st.set_page_config(page_title="GNUvet Moderno", page_icon="🐾", layout="wide")

# --- BANCO DE DADOS (Arquivos JSON) ---
ARQUIVO_PACIENTES = "pacientes.json"
ARQUIVO_VENDAS = "vendas.json"

# --- REGRAS DE NEGÓCIO (Do nosso código anterior) ---
ESPECIES_VALIDAS = ["Cão", "Gato", "Ave", "Coelho"]
RACAS = {
    "Cão": ["Labrador", "Poodle", "Vira-lata", "Golden", "Pastor Alemão"],
    "Gato": ["Persa", "Siamês", "Maine Coon", "SRD"],
    "Ave": ["Calopsita", "Papagaio", "Canário"],
    "Coelho": ["Mini Lion", "Rex", "Srd"]
}
SERVICOS = {
    "Consulta Geral": 150.0,
    "Vacinação": 80.0,
    "Cirurgia": 500.0
}

# --- FUNÇÕES DE PERSISTÊNCIA ---
def carregar_dados(arquivo):
    if os.path.exists(arquivo):
        with open(arquivo, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def salvar_dados(lista, arquivo):
    with open(arquivo, "w", encoding="utf-8") as f:
        json.dump(lista, f, indent=4, ensure_ascii=False)

# --- INTERFACE ---
st.title("🐾 GNUvet Moderno")
st.markdown("Gestão Veterinária: Históricos, Terapias e Faturamento")

# Menu Lateral ou Abas
aba_cad, aba_hist, aba_vendas = st.tabs(["📝 Cadastro", "📋 Prontuários", "💰 Vendas & Financeiro"])

# 1. ABA DE CADASTRO COM VALIDAÇÕES
with aba_cad:
    st.header("Novo Registro de Paciente")
    with st.form("form_cadastro"):
        col1, col2 = st.columns(2)
        with col1:
            nome = st.text_input("Nome do Animal (Apenas letras)")
            especie = st.selectbox("Espécie", ESPECIES_VALIDAS)
            # Lógica de raça dinâmica baseada na espécie escolhida
            raca = st.selectbox("Raça", RACAS.get(especie, ["Outra"]))
        with col2:
            dono = st.text_input("Nome do Proprietário")
            data_vacina = st.date_input("Data da Última Vacina")
            
        historico = st.text_area("Histórico Clínico e Terapias")
        
        btn_salvar = st.form_submit_button("Finalizar Cadastro")
        
        if btn_salvar:
            # Validação simples (mesma lógica do terminal)
            if nome.replace(" ", "").isalpha() and dono.replace(" ", "").isalpha():
                pacientes = carregar_dados(ARQUIVO_PACIENTES)
                novo_p = {
                    "nome": nome.title(),
                    "especie": especie,
                    "raca": raca,
                    "dono": dono.title(),
                    "historico": historico,
                    "data_vacina": str(data_vacina)
                }
                pacientes.append(novo_p)
                salvar_dados(pacientes, ARQUIVO_PACIENTES)
                st.success(f"✅ {nome} cadastrado com sucesso!")
            else:
                st.error("⚠️ Erro: Nomes devem conter apenas letras.")

# 2. ABA DE HISTÓRICO (PRONTUÁRIOS)
with aba_hist:
    st.header("Manutenção de Histórico de Pacientes")
    pacientes = carregar_dados(ARQUIVO_PACIENTES)
    if pacientes:
        st.dataframe(pacientes, use_container_width=True)
    else:
        st.info("Nenhum prontuário encontrado.")

# 3. ABA DE VENDAS E FINANCEIRO
with aba_vendas:
    st.header("Módulo de Faturamento (Invoicing)")
    pacientes = carregar_dados(ARQUIVO_PACIENTES)
    
    if not pacientes:
        st.warning("Cadastre um paciente para habilitar as vendas.")
    else:
        col_v1, col_v2 = st.columns(2)
        with col_v1:
            st.subheader("Registrar Novo Serviço")
            # Seleção de paciente por nome para ser intuitivo
            lista_nomes = [p['nome'] for p in pacientes]
            paciente_venda = st.selectbox("Selecione o Paciente", lista_nomes)
            servico_nome = st.selectbox("Serviço", list(SERVICOS.keys()))
            valor = SERVICOS[servico_nome]
            
            if st.button("Confirmar Venda"):
                vendas = carregar_dados(ARQUIVO_VENDAS)
                nova_venda = {
                    "paciente": paciente_venda,
                    "servico": servico_nome,
                    "valor": valor,
                    "data": datetime.now().strftime("%d/%m/%Y %H:%M")
                }
                vendas.append(nova_venda)
                salvar_dados(vendas, ARQUIVO_VENDAS)
                st.success(f"✅ Venda de R$ {valor:.2f} registrada!")

        with col_v2:
            st.subheader("Resumo Financeiro")
            vendas = carregar_dados(ARQUIVO_VENDAS)
            if vendas:
                total = sum(v['valor'] for v in vendas)
                st.metric("Faturamento Total", f"R$ {total:.2f}")
                st.write("Últimas Transações:")
                st.table(vendas[-5:]) # Mostra as últimas 5 vendas