# 📈 Simulador de Investimentos - Renda Fixa

App web interativo construído com **Python + Streamlit** que compara os principais investimentos de renda fixa do Brasil e projeta a evolução patrimonial ao longo do tempo — com cálculo correto de IR regressivo e rentabilidade real descontada pela inflação.

---

## ✨ Funcionalidades

- **7 produtos simulados simultaneamente:** CDB, LCI, LCA, Tesouro Selic, Tesouro IPCA+, Tesouro Prefixado e Fundos de Investimento
- **IR regressivo** automático por prazo (22,5% → 15%) com isenção correta para LCI/LCA
- **Gráfico interativo** (Plotly) da evolução patrimonial bruta e líquida mês a mês
- **Tabela comparativa** com rentabilidade bruta, líquida e real (descontando IPCA)
- **Destaque automático** do melhor investimento pelo retorno líquido
- **Tema escuro profissional** com paleta de azuis e verdes

---

## 🛠 Tecnologias

| Tecnologia | Versão | Função |
|---|---|---|
| Python | 3.11+ | Linguagem principal |
| Streamlit | ≥ 1.35 | Interface web interativa |
| Plotly | ≥ 5.22 | Gráficos interativos |
| Pandas | ≥ 2.2 | Manipulação de dados |

---

## 🚀 Como rodar localmente

### Pré-requisitos
- Python 3.11 ou superior instalado
- `pip` disponível no terminal

### Passo a passo

```bash
# 1. Clone o repositório
git clone https://github.com/SEU_USUARIO/simulador-investimentos.git
cd simulador-investimentos

# 2. (Recomendado) Crie e ative um ambiente virtual
python -m venv .venv

# No Windows:
.venv\Scripts\activate
# No macOS/Linux:
source .venv/bin/activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Execute o app
streamlit run app.py
```

O app abrirá automaticamente em `http://localhost:8501`.

### Parâmetros configuráveis (sidebar)

| Parâmetro | Padrão | Descrição |
|---|---|---|
| Valor inicial | R$ 10.000 | Aporte único inicial |
| Aporte mensal | R$ 500 | Contribuição recorrente |
| Prazo | 36 meses | Horizonte da simulação |
| CDI / Selic | 10,5% a.a. | Taxa básica de referência |
| IPCA | 4,8% a.a. | Inflação para cálculo real |
| % CDI do CDB | 110% | Percentual do CDI oferecido |
| % CDI LCI/LCA | 90% / 88% | Percentual do CDI (sem IR) |
| Spread IPCA+ | 6,0% a.a. | Juro real do Tesouro IPCA+ |
| Taxa prefixada | 12,5% a.a. | Taxa fixa do Tesouro Pré |
| Rentab. Fundo | 12,0% a.a. | Rentabilidade bruta do fundo |
| Taxa adm. Fundo | 1,0% a.a. | Taxa de administração do fundo |

---

## 📁 Estrutura do projeto

```
investimentos/
├── app.py            # Interface Streamlit (UI, gráficos, tabelas)
├── calculadora.py    # Lógica pura de cálculo dos investimentos
├── requirements.txt  # Dependências Python
└── README.md         # Documentação
```

**`calculadora.py`** — contém funções puras e independentes para cada produto, facilitando testes unitários e reuso.

**`app.py`** — orquestra a UI: lê os parâmetros da sidebar, chama a calculadora e renderiza os gráficos e tabelas.

---

## 📊 Metodologia de cálculo

- **Juros compostos mensais** com aporte recorrente ao final de cada período
- **IR regressivo** aplicado sobre o ganho total no momento do resgate:
  - Até 6 meses: 22,5%
  - 7–12 meses: 20,0%
  - 13–24 meses: 17,5%
  - Acima de 24 meses: 15,0%
- **LCI/LCA:** isentos de IR para pessoa física (Lei 11.033/2004)
- **Rentabilidade real:** desconta a inflação acumulada (IPCA) sobre o capital total investido
- **Tesouro Selic:** modelado como 100% da Selic (≈ CDI)
- **Tesouro IPCA+:** taxa efetiva = (1 + IPCA) × (1 + spread) - 1
- **Fundo:** IR sobre ganho no resgate (simplificado; come-cotas não implementado)

> ⚠️ Este simulador tem fins educacionais. Não constitui recomendação de investimento. Consulte um assessor financeiro certificado (CFP®) antes de tomar decisões.

---

## 👤 Sobre o desenvolvedor

<!-- Preencha com suas informações -->

**[Seu Nome]**

[Breve bio — ex: Desenvolvedor de software apaixonado por finanças pessoais e visualização de dados.]

- 🌐 [Seu site ou portfólio](https://seusite.com)
- 💼 [LinkedIn](https://linkedin.com/in/seuperfil)
- 🐙 [GitHub](https://github.com/seuperfil)
- 📧 [seu@email.com](mailto:seu@email.com)

---

*Feito com ❤️ e Python · [Streamlit](https://streamlit.io) · [Plotly](https://plotly.com)*
