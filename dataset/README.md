# dataset

Esta pasta guarda a base de conhecimento do agente: as políticas da Quantum Commerce.

O conteúdo vem da **Quantum Commerce API**, em `/api/v1/kb`. Para baixar:

```bash
cd backend
python baixar_kb.py
```

O script grava aqui os seis documentos:

```
dataset/
├── README.md
├── quantum_damage.md      # avarias e extravios
├── quantum_faq.md         # perguntas frequentes
├── quantum_returns.md     # trocas e devoluções
├── quantum_security.md    # segurança e conduta do atendimento
├── quantum_shipping.md    # entregas
└── quantum_warranty.md    # garantia
```

O `kb.py` lê esta pasta pelo `DATASET_DIR` do `.env` do backend (padrão: `../dataset`)
e divide cada arquivo pelas seções `## `. Por isso:

- não edite nem renomeie os arquivos: o agente cita `doc` e `secao` exatamente como estão aqui;
- a versão de cada documento está no cabeçalho; se a base mudar na API, rode `python baixar_kb.py`
  e depois `python kb.py indexar` de novo.

Guia da base na API: https://github.com/ivanlinscosta/tool-automation-fiap/blob/main/docs/KNOWLEDGE_BASE.md
