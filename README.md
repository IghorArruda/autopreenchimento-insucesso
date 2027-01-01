# ⚡ AutoPreenchimento v2.0 — Automação Comercial & Analytics de Insucessos

Aplicação web open-source desenvolvida em **Python**, **Streamlit** e **SQLite** para automatizar a geração de relatos padronizados de insucesso em atendimentos de campo (Instalação e Retirada) e estruturar uma base analítica pronta para Business Intelligence.

🔗 **[Acessar Aplicação Online](https://streamlit.app)**

---

## 🎯 Por que este projeto foi criado? (Problema e Impacto)

Na rotina técnica externa, quando uma **Instalação** ou **Retirada** não pode ser concluída no cliente, o técnico precisa enviar imediatamente um relatório padronizado ao time comercial via WhatsApp para disparar o reagendamento. Fazer isso manualmente pelo celular gerava três gargalos:

* **Lentidão operacional em campo:** Copiar e colar manualmente número de Chamado, SAP, PC/NF, endereço e razão social de sistemas internos tomava vários minutos por ocorrência.
* **Erros de digitação e falta de padrão:** Mensagens enviadas fora do padrão atrasavam a tratativa da equipe comercial.
* **Perda de inteligência operacional:** As ocorrências ficavam perdidas em conversas de chat, sem histórico estruturado para identificar os principais motivos de bloqueio.

### ✅ Solução e Impacto Prático
* **Extração Automática via Regex:** O técnico cola o bloco bruto de texto da rota e o algoritmo extrai instantaneamente 11 campos-chave (Data, Parada, Cliente, Cidade, PC/NF, Endereço, Modelo, Chamado, SAP, Território e Telemetria), reduzindo o tempo de preenchimento em até **80%**.
* **Foco nos Fluxos Comerciais Críticos:** Interface enxuta dedicada exclusivamente às tratativas comerciais de **Instalação** e **Retirada**, com botão dedicado de **cópia em 1 toque** para WhatsApp.
* **Base Analítica Integrada (SQLite + CSV para Power BI):** Cada ocorrência gerada alimenta automaticamente um painel interno com KPIs, gráfico de Pareto dos motivos de bloqueio e exportação em CSV estruturado para análises avançadas no Power BI.

---

## 🎥 Demonstração Geral (v2.0)

<p align="center">
  <img src="demo_autopreenchimento_v2_hd.gif" alt="Demonstração do AutoPreenchimento v2.0" width="520">
</p>

---

## 📊 Inteligência de Dados e Integração com Power BI

A principal evolução da versão 2.0 é transformar o registro operacional em **ativo analítico**:

* **Mensuração dos Maiores Motivos de Insucesso:** Ao categorizar cada ocorrência no momento do registro (*Cliente ausente*, *Infraestrutura pendente*, *Recusa comercial*, etc.), o histórico permite identificar exatamente onde estão os maiores gargalos da operação e agir preventivamente antes do deslocamento técnico.
* **Exportação Estruturada em CSV para Power BI:** O botão **📥 Baixar Base CSV para Power BI** gera um arquivo limpo, padronizado e com separador compatível (`;`, UTF-8), pronto para ser importado diretamente no **Power BI** (ou Excel) para cruzamento com indicadores de produtividade, rotas e consumo de peças.

<p align="center">
  <img src="historico_bi_csv.png" alt="Histórico Estruturado e Exportação CSV para Power BI" width="700">
</p>

---

## 🚀 Funcionalidades Principais

1. **⚡ Gerador Comercial Inteligente:**
   * Parse automático via expressões regulares (`re`) com feedback visual imediato dos campos detectados.
   * Modo **Exemplo Demo** com dados fictícios seguros para testes rápidos sem expor informações sensíveis.
   * Formatação automática no padrão corporativo de WhatsApp com botão de cópia de largura total (`📋 COPIAR TEXTO PARA WHATSAPP`).

2. **📊 Painel Analítico & Exportação BI:**
   * Indicadores em tempo real: Total de Insucessos, Instalações, Retiradas e Principal Gargalo Operacional.
   * Gráfico de distribuição por categoria de bloqueio (Pareto).
   * Exportação da base histórica completa em **`.csv` (UTF-8)** pronta para modelagem no Power BI.

---

## 📂 Estrutura do Projeto

```text
autopreenchimento-insucesso/
├── app.py                           # Interface web, motor Regex, SQLite e Painel BI
├── requirements.txt                 # Dependências do projeto (Streamlit, Pandas)
├── demo_autopreenchimento_v2_hd.gif # Demonstração animada da interface v2.0
├── historico_bi_csv.png             # Captura da tabela estruturada e botão CSV
└── README.md                        # Documentação do projeto
```

---

## 💻 Como Instalar e Rodar Localmente

### Pré-requisitos
* **Python 3.8+** instalado na máquina
* **Git** instalado

### Passo a passo

1. **Clone este repositório:**
   ```bash
   git clone https://github.com
   ```

2. **Acesse a pasta do projeto:**
   ```bash
   cd autopreenchimento-insucesso
   ```

3. **Crie e ative um ambiente virtual (opcional, mas recomendado):**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # Linux / macOS
   python3 -m venv venv
   source venv/bin/activate
   ```

4. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Execute a aplicação:**
   ```bash
   streamlit run app.py
   ```
   *(O aplicativo abrirá automaticamente no navegador em `http://localhost:8501`).*

---

## 🛠 Tecnologias Utilizadas
* **Linguagem:** Python
* **Framework Web:** Streamlit
* **Extração de Dados:** Expressões Regulares (`re`)
* **Manipulação & Exportação:** Pandas
* **Banco de Dados:** SQLite3

---

## ✅ Evoluções Entregues (Versão 2.0)
* [x] **Refatoração Orientada ao Negócio:** Foco exclusivo nos fluxos comerciais de *Instalação* e *Retirada*, removendo atividades tratadas diretamente no sistema interno.
* [x] **Experiência Mobile (UX):** Inclusão de botão de largura total para cópia instantânea da mensagem formatada no WhatsApp e quebra de linha automática.
* [x] **Camada de Dados e BI:** Persistência em SQLite com categorização padronizada de motivos, painel de KPIs/Pareto e exportação CSV para Power BI.
* [x] **Redesign Visual:** Paleta escura de alto contraste com badges de status.

---

## 👤 Autor

Desenvolvido por **Ighor Arruda** — *Analista de Dados & Operações*  
💼 [LinkedIn](https://linkedin.com) | 🐙 [GitHub](https://github.com)
