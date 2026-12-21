# Alocação de Motoristas a Rotas Orientada por Risco: Combinando Visão Computacional e Aprendizado de Máquina

**Disciplina:** Projeto Integrador — Programa de Pós-Graduação em Informática (Ciência de Dados) — UTFPR
**Trilha:** Foco Empreendedor (Relatório Técnico)
**Autor:** Francisco Vando Carneiro Moreira

---

## 1. Resumo

*(150-300 palavras — Introdução, Contexto, Objetivo, Metodologia, Resultados Esperados)*

A alocação de motoristas a rotas em operações de logística e transporte é hoje feita majoritariamente com base em critérios operacionais (disponibilidade, localização, custo), sem considerar sinais de risco comportamental do motorista no momento da decisão. Esse tipo de alocação pode aumentar a exposição a acidentes, atrasos e custos indiretos quando motoristas em condição de fadiga ou distração são designados para rotas longas, noturnas ou críticas. Este projeto propõe um sistema de apoio à decisão composto por três módulos integrados. O primeiro é um classificador baseado em redes neurais convolucionais, treinado sobre uma base pública de imagens de motoristas, que estima um score de risco associado a comportamentos como distração e sonolência. Esse score alimenta um segundo módulo de otimização combinatória, baseado na biblioteca OR-Tools, que resolve o problema de atribuição motorista-rota minimizando o risco agregado da operação sujeito a restrições operacionais (distância, horário, criticidade da carga, risco máximo permitido por rota). Um terceiro módulo, baseado em um modelo de linguagem executado localmente via Ollama, traduz a alocação resultante e seus critérios em explicações em linguagem natural para o gestor da operação. Espera-se, como resultado, um protótipo funcional que demonstre a viabilidade técnica da integração entre percepção visual de risco, decisão de alocação explicável e interface conversacional, servindo como base para uma futura aplicação em operações reais de transporte de carga.

---

## 2. Introdução

### 2.1 Contextualização
A gestão de frotas e motoristas é um desafio central em operações de logística. Decisões de alocação — qual motorista atende qual rota — impactam diretamente custo, prazo e segurança. Avanços recentes em visão computacional permitem monitorar o estado do motorista (fadiga, distração) em tempo real a partir de câmeras já presentes em muitos veículos comerciais, mas esses sinais raramente são incorporados às decisões de planejamento e alocação de recursos.

### 2.2 Motivação
Motoristas em condição de risco (sonolência, distração) alocados em rotas longas ou críticas aumentam a probabilidade de acidentes e atrasos. Hoje, essa informação, quando existe, é usada apenas para alertas pontuais (ex: alarme sonoro no veículo), e não para reconfigurar a alocação de recursos da operação como um todo.

### 2.3 Objetivos
**Geral:** Desenvolver um protótipo que combine um classificador de risco do motorista (visão computacional), um otimizador de alocação (OR-Tools) e uma camada de explicação em linguagem natural (LLM local) para sugerir e justificar atribuições motorista-rota mais seguras.

**Específicos:**
- Treinar um classificador de estado do motorista (distração/sonolência) a partir de uma base pública de imagens;
- Construir um conjunto de dados simulado de rotas e motoristas, incorporando o score de risco como atributo;
- Modelar e resolver o problema de atribuição motorista-rota como um problema de otimização combinatória (OR-Tools), minimizando o risco agregado sujeito a restrições operacionais;
- Integrar um modelo de linguagem executado localmente (Ollama) para gerar explicações em linguagem natural das alocações sugeridas;
- Empacotar os três módulos em containers Docker, viabilizando execução e demonstração integradas;
- Avaliar o protótipo em cenários simulados e discutir sua aplicabilidade.

### 2.4 Justificativa
A integração de sinais de percepção visual com decisões de alocação representa uma extensão pouco explorada na literatura e na prática de mercado, onde essas duas camadas (monitoramento e planejamento) costumam operar de forma desacoplada. O projeto também tem potencial de aplicação direta no contexto de empresas de logística, como a Ottimizia, nas quais decisões de alocação de recursos (veículos, motoristas, rotas) são atividade central.

---

## 3. Principais Concorrentes

O mercado de monitoramento de risco do motorista (Driver Monitoring Systems / fleet video telematics) é consolidado e conta com players relevantes, listados a seguir com seu posicionamento e uma análise do que falta em relação à proposta deste projeto.

| Solução | Foco | O que oferece |
|---|---|---|
| **Mobileye** (fleets) | ADAS + monitoramento interno da cabine | Fusão de câmeras voltadas à estrada e ao motorista; alertas de segurança, pontuação de motorista, identificação de pontos críticos (hotspots); integra-se a sistemas de gestão de frota existentes |
| **Seeing Machines** (Guardian) | Fadiga e distração | Sistema especializado com câmera interna focada no motorista e câmera frontal; voltado a transporte comercial e montadoras (OEM) |
| **SmartDrive / Lytx** | Vídeo + telemetria | Combina análise de câmera voltada à cabine e à via com pontuação comportamental; a Lytx vem integrando coaching por IA (Lytx+, com Geotab) |
| **Samsara** | Dashcams com IA | Detecta condução de risco dentro e fora da cabine, com alertas em tempo real ao motorista e ao gestor; inclui pontuação de motorista e mapa em tempo real |
| **Netradyne (Driver•i)** | Coaching automatizado | Analisa o "dia de condução completo", com pontuação (GreenZone Score) voltada a premiar bons comportamentos e permitir exoneração em eventos |
| **Motive** | Dashcam + dispatch | Detecta comportamentos como uso de celular, fadiga e distância insegura; possui módulo de despacho (Fleet Dispatch), mas sem integração documentada entre o escore de risco e a decisão de alocação de rotas |

**Lacuna identificada e diferencial do projeto:** todas as soluções acima são excelentes em **captar e pontuar** o risco do motorista (via câmeras e IA), e várias oferecem telemetria e ferramentas de despacho em paralelo. Nenhuma delas, porém, integra esse score de risco **diretamente como entrada de um modelo de otimização combinatória** que decide a alocação motorista-rota de forma explicável. Em geral, a pontuação de risco serve para coaching, alertas em tempo real ou relatórios de compliance — a decisão de qual motorista vai para qual rota continua sendo manual ou baseada em critérios puramente operacionais (disponibilidade, custo, localização).

O diferencial deste projeto é fechar esse ciclo: usar o score de risco (percepção) como restrição/custo dentro do próprio problema de otimização (OR-Tools), e explicar a decisão resultante em linguagem natural para o gestor — unindo percepção, decisão operacional e explicabilidade em um único fluxo, em vez de tratá-los como ferramentas desconectadas.

---

## 4. Metodologia / Plano de Trabalho

### 4.1 Ferramentas e tecnologias
- Python, PyTorch/TensorFlow (classificador de visão computacional)
- Base pública: State Farm Distracted Driver Detection (Kaggle)
- Google OR-Tools (CP-SAT), para o módulo de otimização da alocação
- Ollama, para execução local de um modelo de linguagem (ex: Llama 3 ou Mistral), responsável pela camada de explicação
- MLflow, para rastreamento de experimentos (tracking), versionamento e registro (model registry) do classificador de risco
- Seq, para observabilidade (logs estruturados) de todos os módulos do sistema, operando on-premises
- Docker / Docker Compose, para empacotar e orquestrar os módulos (API de percepção + otimização, serviço MLflow, serviço Ollama, serviço Seq)
- Simulação de dados de rotas (dados sintéticos com distribuições plausíveis)

### 4.2 Etapas
1. Levantamento e preparação da base de imagens de motoristas
2. Treinamento do classificador de risco (CNN com transfer learning), com tracking de experimentos no MLflow (métricas, hiperparâmetros, artefatos)
3. Registro e versionamento do modelo treinado no MLflow Model Registry
4. Geração de dataset sintético de rotas/motoristas, incorporando o score de risco
5. Modelagem e resolução do problema de atribuição motorista-rota via OR-Tools
6. Integração do módulo de explicação via LLM local (Ollama), consumindo a saída estruturada da otimização
7. Instrumentação de logs estruturados em todos os módulos, com envio para o Seq (observabilidade on-premises)
8. Containerização dos módulos em Docker (API, MLflow, Ollama, Seq) e orquestração via Docker Compose
9. Avaliação integrada do pipeline (percepção → otimização → explicação)
10. Documentação dos resultados e limitações

### 4.3 Cronograma (exemplo)
| Etapa | Semanas |
|---|---|
| Levantamento de dados e base de imagens | 1-2 |
| Treinamento do classificador de risco | 3-4 |
| Geração de dados sintéticos de alocação | 4-5 |
| Modelagem e resolução via OR-Tools | 5-6 |
| Integração com LLM local (Ollama) | 6-7 |
| Containerização (Docker) e integração dos módulos | 7 |
| Avaliação integrada e ajustes | 7-8 |
| Redação do relatório final | 8 |

---

## 5. Resultados Esperados

- Um classificador de estado do motorista (risco) com desempenho reportado (acurácia/F1) sobre a base pública.
- Um modelo de otimização (OR-Tools) que, dado um conjunto de motoristas (com score de risco) e rotas, resolve a atribuição que minimiza risco agregado respeitando restrições operacionais.
- Uma camada de explicação em linguagem natural (LLM local via Ollama) que traduz a alocação sugerida e seus critérios para o gestor da operação. Em teste no ambiente de desenvolvimento (CPU, sem GPU dedicada, modelo Llama 3.2 3B), a geração de cada explicação levou cerca de 45 segundos, latência compatível com um painel de decisão diária (não um caso de uso em tempo real), mas que deve ser considerada ao planejar o hardware de produção.
- Protótipo demonstrável, com os três módulos containerizados em Docker, evidenciando a integração ponta a ponta (percepção → otimização → explicação).
- Potencial de aplicação: apoio à decisão em operações de logística que já possuem infraestrutura de monitoramento de motoristas (câmeras/telemetria), como ponto de partida para incorporação em sistemas de planejamento como os da Ottimizia.

---

## 6. Riscos e Plano de Mitigação

| Risco | Probabilidade | Impacto | Mitigação |
|---|---|---|---|
| Dataset público não refletir o cenário real da Ottimizia | Alta | Médio | Deixar explícito que é uma prova de conceito; discutir caminho para dados reais futuramente |
| Dados sintéticos de alocação não serem realistas | Média | Médio | Basear distribuições em literatura/benchmarks de logística conhecidos |
| Classificador de VC ter desempenho baixo em classes raras (ex: sonolência severa) | Média | Médio | Usar data augmentation e, se necessário, simplificar classes |
| Prazo apertado para três módulos integrados | Alta | Alto | Priorizar funcionamento end-to-end simples (versão mínima de cada módulo) antes de refinar |
| Modelo local via Ollama não rodar com desempenho aceitável no hardware disponível | Confirmado (ambiente sem GPU) | Médio | Usar modelo pequeno (Llama 3.2 3B); latência observada de ~45s por explicação em CPU é aceitável para o caso de uso (painel de decisão diária), mas exige aumentar os timeouts de rede entre os serviços e deve ser revisitada com GPU dedicada caso o produto evolua para uso em tempo real |
| Complexidade de integração entre containers (API + Ollama) | Média | Baixo | Usar Docker Compose com contratos simples (REST/JSON) entre os serviços |

---

## Anexo: Canvas (Business Model Canvas)

| Bloco | Conteúdo |
|---|---|
| **Proposta de Valor** | Alocar motoristas a rotas de forma automática, considerando o risco de fadiga/distração estimado por visão computacional, reduzindo a exposição a acidentes sem abrir mão de critérios operacionais (distância, prazo, criticidade da carga). A decisão é explicada em linguagem natural para o gestor, tornando o processo auditável e confiável — não é uma "caixa-preta". |
| **Segmentos de Clientes** | Empresas de transporte de carga e logística com frotas médias/grandes que já possuem (ou estão implantando) câmeras voltadas ao motorista; gestores de frota e de operações responsáveis pela escala diária; em um primeiro momento, um cliente-piloto como a própria Ottimizia ou um de seus clientes de alocação de recursos. |
| **Canais** | Venda direta/consultiva a empresas de logística (B2B); integração como módulo adicional dentro de plataformas de gestão de frota já existentes (parcerias com fornecedores de telemetria/câmeras); apresentação em eventos do setor de logística e transporte. |
| **Relacionamento com Clientes** | Suporte técnico dedicado na fase de implantação (configuração de rotas, restrições, calibração do modelo de risco); acompanhamento periódico de métricas de risco agregado e acidentes evitados como prova de valor contínua. |
| **Fontes de Receita** | Licenciamento por assinatura (SaaS), cobrado por veículo/motorista monitorado ao mês; camada premium para customização do modelo de risco e das explicações por cliente; possível modelo híbrido com taxa de implantação inicial. |
| **Recursos-Chave** | Modelo de visão computacional treinado e versionado (MLflow); motor de otimização (OR-Tools); infraestrutura local de LLM (Ollama) para explicação, evitando dependência de APIs externas e problemas de privacidade de dados sensíveis de motoristas; equipe com conhecimento em ciência de dados e logística. |
| **Atividades-Chave** | Treinamento e atualização contínua do classificador de risco; manutenção do motor de alocação e de suas restrições operacionais; geração e validação das explicações do LLM; integração com sistemas de telemetria/câmeras de clientes; observabilidade e monitoramento do pipeline em produção (Seq). |
| **Parcerias-Chave** | Fornecedores de câmeras/telemetria embarcada (fonte das imagens); empresas de logística para validação e dados reais (substituindo progressivamente a base pública usada no protótipo); possíveis parcerias acadêmicas (UTFPR) para evolução do modelo. |
| **Estrutura de Custos** | Infraestrutura de hospedagem (ou on-premises, como neste protótipo, via Docker); custo computacional de treinamento e re-treinamento do modelo de visão computacional; manutenção e evolução do software; suporte ao cliente. |
