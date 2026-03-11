import streamlit as st
import pandas as pd
import sqlite3
import io

# 1. ESTILO MACKENZIE RIO - TI EDITION
st.set_page_config(page_title="Controle de Ativos TI - Mackenzie", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #FDFBFB; }
    h1, h2, h3 { color: #8B0000 !important; font-family: 'Segoe UI', sans-serif; }
    
    /* Tabela com linhas alternadas (Zebra) e divisões */
    [data-testid="stDataFrame"] td, [data-testid="stDataFrame"] th {
        border: 1px solid #D3D3D3 !important;
    }
    [data-testid="stDataFrame"] tr:nth-child(even) { background-color: #F9F9F9; }

    /* Botões Mackenzie */
    .stButton>button { width: 100%; border-radius: 8px; font-weight: bold; height: 3.5em; }
    .btn-excluir button { background-color: #8B0000 !important; color: white !important; }
    .btn-incluir button { background-color: #2E7D32 !important; color: white !important; }
    
    .card-mack {
        background-color: white; padding: 20px; border-radius: 10px;
        border-top: 5px solid #8B0000; box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    </style>
""", unsafe_allow_html=True)

# 2. BANCO DE DADOS
conn = sqlite3.connect('ativos_mack.db')

# 3. SIDEBAR (LOGOTIPO E IMPORTAÇÃO)
with st.sidebar:
    try:
        st.image("logo.png", width=200)
    except:
        st.image("https://www.mackenzie.br/fileadmin/Layout/Images/logo_mackenzie.png", width=200)
    
    st.markdown("---")
    st.header("📥 Importar Planilha")
    upload = st.file_uploader("Selecione o arquivo CSV do TI", type="csv")
    
    if upload:
        try:
            bytes_data = upload.read()
            try:
                content = bytes_data.decode('utf-8')
            except UnicodeDecodeError:
                content = bytes_data.decode('iso-8859-1')
            
            sep = ';' if ';' in content else ','
            new_data = pd.read_csv(io.StringIO(content), sep=sep, on_bad_lines='skip', engine='python')
            new_data.columns = [c.strip().upper() for c in new_data.columns]
            new_data.to_sql('ativos', conn, if_exists='replace', index=False)
            st.success(f"✅ Sucesso! {len(new_data)} ativos carregados.")
            st.rerun()
        except Exception as e:
            st.error(f"Erro ao processar: {e}")

# 4. CARREGAR DADOS
try:
    df = pd.read_sql('SELECT * FROM ativos', conn)
except:
    df = pd.DataFrame()

# 5. INTERFACE PRINCIPAL
st.markdown("<h1>💻 Controle de Ativos do TI</h1>", unsafe_allow_html=True)

if not df.empty:
    st.markdown(f'<div class="card-mack">Inventário de Tecnologia: <b>{len(df)} ativos registrados</b></div>', unsafe_allow_html=True)

    # BUSCA
    busca = st.text_input("🔍 Localizar ativo por número de PATRIMÔNIO:", placeholder="Ex: 001234")
    
    col_pat = next((c for c in df.columns if 'PATRIMONIO' in c or 'PATRIMÔNIO' in c), df.columns[0])
    df_filtrado = df[df[col_pat].astype(str).str.contains(busca, na=False)] if busca else df

    # AÇÕES
    st.markdown("---")
    c_add, c_del = st.columns(2)

    with c_add:
        with st.expander("➕ Adicionar Equipamento"):
            with st.form("form_add"):
                novos_campos = {}
                f_c1, f_c2 = st.columns(2)
                for i, col in enumerate(df.columns):
                    target = f_c1 if i % 2 == 0 else f_c2
                    novos_campos[col] = target.text_input(f"{col}")
                
                st.markdown('<div class="btn-incluir">', unsafe_allow_html=True)
                if st.form_submit_button("CADASTRAR EQUIPAMENTO"):
                    pd.DataFrame([novos_campos]).to_sql('ativos', conn, if_exists='append', index=False)
                    st.success("Salvo com sucesso!")
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

    with c_del:
        with st.expander("🗑️ Remover do Sistema"):
            escolha = st.selectbox("Selecione o Patrimônio para excluir:", df[col_pat].unique())
            st.markdown('<div class="btn-excluir">', unsafe_allow_html=True)
            if st.button("REMOVER ATIVO DEFINITIVAMENTE"):
                conn.execute(f"DELETE FROM ativos WHERE \"{col_pat}\" = ?", (str(escolha),))
                conn.commit()
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")
    st.write("### 📋 Listagem Geral de Ativos")
    st.dataframe(df_filtrado, use_container_width=True)

    # DOWNLOAD
    output = io.StringIO()
    df.to_csv(output, index=False, sep=';', encoding='utf-8-sig')
    st.download_button("📥 Baixar Relatório Atualizado", output.getvalue(), "ativos_ti_mackenzie.csv", "text/csv")

else:
    st.info("💡 Dashboard do TI pronto para uso. Importe a base de dados na barra lateral.")