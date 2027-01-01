import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import sqlite3
import json
import re
from datetime import datetime

st.set_page_config(
    page_title="AutoPreenchimento v2.0 - Gestão de Insucessos",
    page_icon="⚡",
    layout="centered",
    initial_sidebar_state="collapsed"
)

DB_FILE = "historico_insucessos.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS insucessos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_registro TEXT,
            data_rota TEXT,
            tipo_atividade TEXT,
            cliente TEXT,
            cidade TEXT,
            territorio TEXT,
            modelo_equipamento TEXT,
            chamado TEXT,
            sap TEXT,
            pc TEXT,
            categoria_motivo TEXT,
            motivo_detalhado TEXT,
            solicitante TEXT,
            contato_local TEXT,
            ligou_consultor TEXT
        )
    """)
    conn.commit()
    conn.close()

def salvar_insucesso(registro):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO insucessos (
            data_registro, data_rota, tipo_atividade, cliente, cidade,
            territorio, modelo_equipamento, chamado, sap, pc,
            categoria_motivo, motivo_detalhado, solicitante, contato_local, ligou_consultor
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        registro.get("data", ""),
        registro.get("tipo_atividade", ""),
        registro.get("cliente", ""),
        registro.get("cidade", ""),
        registro.get("territorio", ""),
        registro.get("modelo", ""),
        registro.get("chamado", ""),
        registro.get("sap", ""),
        registro.get("pc", ""),
        registro.get("categoria_motivo", ""),
        registro.get("motivo", ""),
        registro.get("solicitante", ""),
        registro.get("contato_local", ""),
        registro.get("ligou_consultor", "")
    ))
    conn.commit()
    conn.close()

def carregar_historico():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT * FROM insucessos ORDER BY id DESC", conn)
    conn.close()
    return df

def limpar_historico():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM insucessos")
    conn.commit()
    conn.close()

init_db()

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1.2rem 1rem;
        text-align: center;
        margin-bottom: 1rem;
    }
    .main-header h1 {
        color: #f8fafc;
        font-size: 1.65rem;
        font-weight: 700;
        margin: 0;
    }
    .main-header p {
        color: #94a3b8;
        font-size: 0.9rem;
        margin: 0.3rem 0 0 0;
    }
    .badge-v2 {
        background-color: #ef4444;
        color: #ffffff;
        font-size: 0.72rem;
        padding: 2px 8px;
        border-radius: 999px;
        vertical-align: middle;
        margin-left: 6px;
    }
    .card-title {
        font-size: 0.85rem;
        font-weight: 700;
        color: #38bdf8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin: 0.6rem 0 0.6rem 0;
        border-bottom: 1px solid #334155;
        padding-bottom: 0.4rem;
    }
    .detected-field {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 0.55rem 0.75rem;
        margin-bottom: 0.45rem;
        font-size: 0.88rem;
    }
    .detected-label {
        font-size: 0.68rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        margin-bottom: 0.15rem;
    }
    .stButton>button[kind="primary"] {
        background-color: #dc2626;
        color: white;
        font-weight: 700;
        height: 50px;
        border-radius: 10px;
        border: none;
    }
    .stButton>button[kind="primary"]:hover {
        background-color: #b91c1c;
    }
</style>
""", unsafe_allow_html=True)

def parse_texto_bruto(texto):
    dados = {}
    if not texto or not texto.strip():
        return dados

    linhas = [l.strip() for l in texto.split('\n') if l.strip()]
    texto_flat = texto

    m = re.search(r'(\d{2}/\d{2}/\d{4})', texto_flat)
    dados['data'] = m.group(1) if m else ''

    m = re.search(r'Parada\s+(\d+)', texto_flat)
    dados['parada'] = m.group(1) if m else ''

    m = re.search(r'(?:NF|ITENS:)\s*([A-Z0-9]+)', texto_flat)
    dados['pc'] = m.group(1) if m else ''

    m = re.search(r'Modelo:\s*(.+)', texto_flat)
    dados['modelo'] = m.group(1).strip() if m else ''

    m = re.search(r'Chamado:\s*(\d+)', texto_flat)
    dados['chamado'] = m.group(1) if m else ''

    m = re.search(r'SAP:\s*(\d+)', texto_flat)
    dados['sap'] = m.group(1) if m else ''

    m = re.search(r'Territorio:\s*(\S+)', texto_flat)
    dados['territorio'] = m.group(1) if m else ''

    m = re.search(r'Possui Telemetria:\s*(\S+)', texto_flat)
    dados['telemetria'] = m.group(1) if m else ''

    m = re.search(r'(R\s+[^,\n]+|Av\.?\s+[^,\n]+|Rua\s+[^,\n]+|Avenida\s+[^,\n]+)', texto_flat)
    dados['endereco'] = m.group(1).strip() if m else ''

    tipos_atividade = ['Instalacao', 'Instalação', 'Chamado', 'Preventiva', 'Retirada', 'Chamado Modem']
    tipo_idx = -1
    for i, linha in enumerate(linhas):
        if any(t.lower() in linha.lower() for t in tipos_atividade):
            tipo_idx = i
            break

    linhas_usadas = set()
    for i, linha in enumerate(linhas):
        if dados['data'] and dados['data'] in linha:
            linhas_usadas.add(i)
            continue
        if dados['parada'] and f"Parada {dados['parada']}" in linha:
            linhas_usadas.add(i)
            continue
        if dados['pc'] and dados['pc'] in linha and ('NF' in linha or 'ITENS' in linha or 'Download' in linha):
            linhas_usadas.add(i)
            continue
        if dados['modelo'] and f"Modelo: {dados['modelo']}" in linha:
            linhas_usadas.add(i)
            continue
        if dados['chamado'] and f"Chamado: {dados['chamado']}" in linha:
            linhas_usadas.add(i)
            continue
        if dados['sap'] and f"SAP: {dados['sap']}" in linha:
            linhas_usadas.add(i)
            continue
        if dados['territorio'] and f"Territorio: {dados['territorio']}" in linha:
            linhas_usadas.add(i)
            continue
        if dados['telemetria'] and f"Possui Telemetria: {dados['telemetria']}" in linha:
            linhas_usadas.add(i)
            continue
        if dados['endereco'] and dados['endereco'] in linha:
            linhas_usadas.add(i)
            continue
        if i == tipo_idx:
            linhas_usadas.add(i)
            continue
        excluir = ['Esconder', 'Download', 'Mapa', 'Comentario', 'COMENTARIO', 'AGENDAMENTO', 'LEVAR', 'ARMARIO']
        if any(exc.lower() in linha.lower() for exc in excluir):
            linhas_usadas.add(i)
            continue
        if len(linha) <= 2 or linha.isdigit():
            linhas_usadas.add(i)
            continue
        if linha.startswith('R ') or linha.startswith('Av') or linha.startswith('Rua') or linha.startswith('Avenida'):
            linhas_usadas.add(i)
            continue

    candidatos = [(i, linha) for i, linha in enumerate(linhas) if i not in linhas_usadas]
    dados['cliente'] = ''
    dados['cidade'] = ''

    if len(candidatos) >= 2:
        candidatos_ordenados = sorted(candidatos, key=lambda x: len(x[1]), reverse=True)
        dados['cliente'] = candidatos_ordenados[0][1]
        for idx, linha in candidatos_ordenados[1:]:
            if linha != dados['cliente'] and len(linha) < 50:
                dados['cidade'] = linha
                break
    elif len(candidatos) == 1:
        dados['cliente'] = candidatos[0][1]

    return dados

def render_botao_copiar(texto):
    texto_json = json.dumps(texto)
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
        body {{
            margin: 0;
            padding: 0;
            background-color: transparent;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }}
        .copy-btn {{
            width: 100%;
            height: 52px;
            background-color: #16a34a;
            color: #ffffff;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            font-weight: 700;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            box-shadow: 0 4px 10px rgba(22, 163, 74, 0.3);
            transition: background-color 0.2s, transform 0.1s;
        }}
        .copy-btn:active {{
            transform: scale(0.98);
        }}
        .copy-btn.copied {{
            background-color: #0284c7;
        }}
    </style>
    </head>
    <body>
        <button id="btnCopiar" class="copy-btn" onclick="copiarTexto()">
            📋 COPIAR TEXTO PARA WHATSAPP
        </button>
        <script>
            const textoParaCopiar = {texto_json};
            function copiarTexto() {{
                const btn = document.getElementById("btnCopiar");
                if (navigator.clipboard && navigator.clipboard.writeText) {{
                    navigator.clipboard.writeText(textoParaCopiar).then(() => {{
                        btn.innerText = "✅ TEXTO COPIADO COM SUCESSO!";
                        btn.classList.add("copied");
                        setTimeout(() => {{
                            btn.innerText = "📋 COPIAR TEXTO PARA WHATSAPP";
                            btn.classList.remove("copied");
                        }}, 2500);
                    }}).catch(() => fallbackCopy(btn));
                }} else {{
                    fallbackCopy(btn);
                }}
            }}
            function fallbackCopy(btn) {{
                const area = document.createElement("textarea");
                area.value = textoParaCopiar;
                document.body.appendChild(area);
                area.select();
                document.execCommand("copy");
                document.body.removeChild(area);
                btn.innerText = "✅ TEXTO COPIADO COM SUCESSO!";
                btn.classList.add("copied");
                setTimeout(() => {{
                    btn.innerText = "📋 COPIAR TEXTO PARA WHATSAPP";
                    btn.classList.remove("copied");
                }}, 2500);
            }}
        </script>
    </body>
    </html>
    """
    components.html(html_code, height=62)

st.markdown("""
<div class="main-header">
    <h1>⚡ AutoPreenchimento <span class="badge-v2">v2.0</span></h1>
    <p>Automação Comercial & Analytics de Insucessos em Campo</p>
</div>
""", unsafe_allow_html=True)

aba_gerador, aba_bi = st.tabs(["⚡ Gerador Comercial", "📊 Histórico & BI"])

with aba_gerador:
    col_tipo, col_demo = st.columns([2, 1])

    with col_tipo:
        modelo = st.selectbox(
            "📋 Tipo de Atividade Comercial",
            ["Instalação", "Retirada"],
            index=0,
            help="Selecione o fluxo comercial de instalação ou retirada"
        )

    with col_demo:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("📋 Exemplo Demo", use_container_width=True, help="Preenche com dados fictícios"):
            st.session_state.texto_bruto = """00/00/0000 - Parada 0	Esconder
Rio de Janeiro
Empresa Demonstracao LTDA
Instalacao
Download NF 99A9999999
Rua das Flores, 123 - Centro Rio de Janeiro RJ
Mapa
Comentario: Nenhum
COMENTARIO AGENDAMENTO: LEVAR ARMARIO
Modelo: EQP-2000 PRO
Chamado: 9999999
SAP: 8888888
ITENS: 99A9999999
Territorio: CENTRO
Possui Telemetria: NAO."""
            st.session_state.solicitante = "Carlos Silva"
            st.session_state.categoria_motivo = "Cliente ausente / Local fechado"
            st.session_state.motivo = "Cliente ausente no horário agendado. Aguardando reagendamento."
            st.session_state.contato_local = "Porteiro do prédio"
            st.session_state.ligou_consultor = "Sim"
            st.rerun()

    col_input, col_manual = st.columns([1.1, 0.9])

    with col_input:
        st.markdown('<div class="card-title">📥 1. Cole os Dados da Rota</div>', unsafe_allow_html=True)
        texto_bruto = st.text_area(
            "Texto da rota:",
            height=190,
            key="texto_bruto",
            placeholder="Cole o texto completo da rota do dia...",
            label_visibility="collapsed"
        )

        dados = parse_texto_bruto(texto_bruto)

        if dados:
            st.markdown('<div class="card-title">🔍 Campos Extraídos (Regex)</div>', unsafe_allow_html=True)
            campos_detectados = [
                ('data', '📅 Data'), ('parada', '📍 Parada'), ('cliente', '🏢 Cliente'),
                ('cidade', '🌆 Cidade'), ('pc', '📦 PC/NF'), ('endereco', '📍 Endereço'),
                ('modelo', '🔧 Modelo'), ('chamado', '📞 Chamado'), ('sap', '📋 SAP'),
                ('territorio', '🗺️ Território'), ('telemetria', '📡 Telemetria')
            ]

            cols = st.columns(2)
            for i, (key, label) in enumerate(campos_detectados):
                with cols[i % 2]:
                    valor = dados.get(key, '')
                    cor = '#4ade80' if valor else '#f87171'
                    st.markdown(
                        '<div class="detected-field">'
                        '<div class="detected-label">' + label + '</div>'
                        '<div style="color: ' + cor + '; font-weight: 600;">' + (valor if valor else 'Não detectado') + '</div>'
                        '</div>',
                        unsafe_allow_html=True
                    )

    with col_manual:
        st.markdown('<div class="card-title">✏️ 2. Tratativa Comercial</div>', unsafe_allow_html=True)

        solicitante = st.text_input(
            "👤 Solicitante",
            key="solicitante",
            placeholder="Nome do solicitante"
        )

        categoria_motivo = st.selectbox(
            "🏷️ Categoria do Bloqueio (BI)",
            [
                "Cliente ausente / Local fechado",
                "Infraestrutura / Ponto pendente",
                "Recusa / Desistência comercial",
                "Divergência de cadastro / Endereço",
                "Equipamento / Peça indisponível",
                "Outro motivo"
            ],
            key="categoria_motivo"
        )

        motivo = st.text_area(
            "📝 Detalhe do Motivo (Texto Comercial)",
            key="motivo",
            height=95,
            placeholder="Descreva o ocorrido no local para o comercial..."
        )

        contato_local = st.text_input(
            "🗣️ Com quem falamos no local?",
            key="contato_local",
            placeholder="Nome / função do contato"
        )

        ligou_consultor = st.selectbox(
            "📞 Ligou para o consultor no ato?",
            ["", "Sim", "Não"],
            key="ligou_consultor"
        )

    st.markdown("---")
    gerar = st.button("⚡ GERAR TEXTO E REGISTRAR", type="primary", use_container_width=True)

    if gerar:
        if not dados.get('cliente'):
            st.error("❌ Não foi possível detectar o cliente. Cole o texto completo da rota.")
        else:
            tipo_formatado = "INSTALACAO" if modelo == "Instalação" else "RETIRADA"
            ligou_fmt = "Nao" if ligou_consultor == "Não" else (ligou_consultor if ligou_consultor else "(  )")

            texto_saida = (
                "❌️❌️ INSUCESSO NA (" + tipo_formatado + ") ❌️❌️\n\n"
                "*RAZAO:* " + dados.get('cliente', '') + "\n"
                "*PC:* " + dados.get('pc', '') + "\n"
                "*CHAMADO* " + dados.get('chamado', '') + "\n"
                "*SAP* " + dados.get('sap', '') + "\n"
                "*CIDADE* " + dados.get('cidade', '') + " \n"
                "*SOLICITANTE:* " + (solicitante if solicitante else '(  )') + "\n"
                "*MOTIVO* " + (motivo if motivo else categoria_motivo) + "\n"
                "*COM QUEM FALAMOS NO LOCAL:* " + (contato_local if contato_local else '(  )') + "\n"
                "*O TECNICO LIGOU PARA O CONSULTOR NO ATO DA OCORRENCIA?* " + ligou_fmt
            )

            registro_db = dict(dados)
            registro_db["tipo_atividade"] = modelo
            registro_db["categoria_motivo"] = categoria_motivo
            registro_db["motivo"] = motivo if motivo else categoria_motivo
            registro_db["solicitante"] = solicitante
            registro_db["contato_local"] = contato_local
            registro_db["ligou_consultor"] = ligou_consultor
            salvar_insucesso(registro_db)

            st.success("✅ Texto gerado e registrado! Use o botão verde abaixo para copiar:")
            st.code(texto_saida, language=None, wrap_lines=True)
            render_botao_copiar(texto_saida)

with aba_bi:
    st.subheader("📊 Painel Analítico de Insucessos")
    df_hist = carregar_historico()

    if not df_hist.empty:
        total_oc = len(df_hist)
        qtd_inst = len(df_hist[df_hist["tipo_atividade"] == "Instalação"])
        qtd_ret = len(df_hist[df_hist["tipo_atividade"] == "Retirada"])
        top_motivo = df_hist["categoria_motivo"].mode()[0]

        k1, k2, k3 = st.columns(3)
        with k1:
            st.metric("Total Insucessos", f"{total_oc}")
        with k2:
            st.metric("Instalações", f"{qtd_inst}")
        with k3:
            st.metric("Retiradas", f"{qtd_ret}")

        st.info(f"🎯 **Principal Gargalo:** {top_motivo}")

        st.markdown("**📈 Distribuição por Categoria de Motivo (Pareto)**")
        contagem_motivos = df_hist["categoria_motivo"].value_counts()
        st.bar_chart(contagem_motivos)

        st.markdown("**📋 Registros Estruturados (Pronto para Power BI)**")
        df_exib = df_hist[[
            "data_registro", "tipo_atividade", "cliente", "cidade",
            "categoria_motivo", "chamado", "sap", "ligou_consultor"
        ]].rename(columns={
            "data_registro": "Data/Hora",
            "tipo_atividade": "Atividade",
            "cliente": "Cliente",
            "cidade": "Cidade",
            "categoria_motivo": "Categoria Motivo",
            "chamado": "Chamado",
            "sap": "SAP",
            "ligou_consultor": "Contato Consultor"
        })
        st.dataframe(df_exib, use_container_width=True, hide_index=True)

        csv_data = df_hist.to_csv(index=False, sep=";", encoding="utf-8-sig").encode("utf-8-sig")
        col_dl, col_clr = st.columns([2, 1])
        with col_dl:
            st.download_button(
                label="📥 Baixar Base CSV para Power BI",
                data=csv_data,
                file_name=f"base_insucessos_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        with col_clr:
            if st.button("🗑️ Limpar Demo", use_container_width=True):
                limpar_historico()
                st.rerun()
    else:
        st.info("Nenhum insucesso registrado ainda. Gere um texto na aba '⚡ Gerador Comercial' para alimentar o painel e a base CSV.")

st.divider()
st.markdown("""
<div style="text-align: center; color: #94a3b8; font-size: 0.8rem; padding: 0.5rem 0;">
    ⚡ AutoPreenchimento v2.0 · Python + Streamlit + SQLite · Portfólio de Dados & Operações
</div>
""", unsafe_allow_html=True)
