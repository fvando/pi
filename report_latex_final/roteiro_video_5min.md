# Roteiro do vídeo de apresentação — versão compacta (~5 min, pronta para gravar)
## Alocação de Motoristas a Rotas Orientada por Risco

Esta é a versão **já cortada** para o pitch de foco empreendedor (3–7 min, sugerido ~5 min). Leia direto, sem precisar decidir cortes na hora de gravar. Para a versão longa, com mais detalhe técnico (útil como referência de estudo), veja `roteiro_video.md`.

---

### 1. Abertura (20s)

> "Olá, meu nome é Francisco Vando Carneiro Moreira, aluno da Especialização em Ciência de Dados da UTFPR. Este é o projeto integrador 'Alocação de Motoristas a Rotas Orientada por Risco: Combinando Visão Computacional e Otimização Combinatória' — um sistema de apoio à decisão que usa visão computacional para estimar o risco de fadiga ou distração de um motorista, otimização combinatória para decidir qual motorista vai para qual rota minimizando esse risco, e um modelo de linguagem local que explica essa decisão para o gestor de frota."

**[Tela: capa/título ou o PDF do relatório aberto na primeira página]**

---

### 2. Problema e diferencial de mercado (40s)

> "O mercado de monitoramento de risco do motorista já é consolidado — Mobileye, Seeing Machines, Lytx, Samsara, Netradyne, Motive, entre outros, são todos bons em captar e pontuar o risco do motorista via câmera. Mas nenhum deles integra esse escore diretamente na decisão de alocação motorista-rota: a pontuação vira alerta, coaching ou relatório de compliance, e a escala de quem vai para qual rota continua manual ou baseada só em critérios operacionais.
>
> Essa lacuna conecta com minha experiência profissional em alocação de recursos e logística, e com pesquisa acadêmica anterior minha na área. A proposta aqui é fechar esse ciclo: usar o risco percebido como entrada do próprio motor de otimização, e explicar a decisão em linguagem natural para o gestor."

**[Tela: Seção "Principais Concorrentes" do relatório]**

---

### 3. Arquitetura, em uma frase (20s)

> "A arquitetura tem três serviços — percepção de risco, otimização via OR-Tools CP-SAT, e explicação via LLM local (Ollama) — orquestrados por um API Gateway e uma interface web em React, tudo containerizado em Docker Compose, subindo com um único comando."

**[Tela: Figura 1 — diagrama de arquitetura]**

---

### 4. Demo ao vivo (2–2,5 min) — a parte mais importante

**[Tela: compartilhar a tela do navegador em `localhost:9080`]**

> "Vamos ver o sistema funcionando de verdade, não só a arquitetura no papel."

- Mostrar o **dashboard geral**: "Aqui temos os motoristas monitorados, o risco alto do dia, as ocorrências dos últimos 7 dias, e este card mostra o status do modelo de percepção — já rodando a CNN treinada, versão 9, registrada no MLflow, com acurácia de validação de 0,88."

- Mostrar o **toggle de idioma** (PT/EN): "A interface também tem suporte a inglês, propagado até a explicação gerada pelo LLM."

- Mostrar o **mapa de ocorrências de risco**: "Este mapa agrega geograficamente as ocorrências de risco, ajudando o gestor a identificar regiões de maior concentração."

- Clicar em **"Gerar alocação do dia"**: "Agora vou gerar uma alocação real — otimização via CP-SAT e depois explicação via LLM local, que leva cerca de 45 segundos em CPU."

  *(corte a edição aqui para não deixar o vídeo parado esperando)*

- Mostrar o **resultado**: "Aqui está a alocação sugerida — motorista, rota, risco — e a explicação gerada pelo LLM, justificando em linguagem natural por que cada motorista foi direcionado àquela rota."

---

### 5. Resultados, com transparência (45s)

> "Sobre maturidade: o classificador de risco passou por seis execuções de treino, documentadas no MLflow. As primeiras, com poucas imagens, serviram para estabilizar o pipeline. O salto veio treinando sobre quase 2700 imagens da base pública State Farm, chegando a 0,88 de acurácia de validação. Uma ressalva importante: essa base não tem uma classe nativa de sonolência, então usei duas categorias de distração prolongada como proxy aproximado — uma limitação que deixo explícita no relatório, com o treinamento sobre a base completa como próximo passo. Já os módulos de otimização, explicação e a interface web estão implementados e funcionais de ponta a ponta — é o que acabei de mostrar rodando."

**[Tela: diagrama de mapeamento das classes da State Farm, no relatório]**

---

### 6. Modelo de negócio e encerramento (30s)

> "Em termos de modelo de negócio, a proposta é um SaaS licenciado por motorista monitorado, voltado a empresas de logística que já têm ou estão implantando câmeras de cabine, com um cliente-piloto inicial dentro do ecossistema onde já atuo profissionalmente.
>
> Com isso encerro a apresentação. Obrigado."

**[Tela: última página do relatório ou slide de agradecimento]**

---

## Dicas de gravação

- Este roteiro já está no tamanho certo (~5 min) — leia direto, sem precisar cortar nada na hora.
- Mostre seu rosto pelo menos na abertura e no encerramento (webcam em canto da tela, ou corte para câmera).
- Grave a demo (seção 4) **primeiro e separadamente**, em tela cheia do navegador — narre depois por cima, ou edite o corte de espera do LLM (~45s) para não arrastar.
- Use OBS Studio (gratuito) ou o gravador de tela nativo do Windows (`Win + Alt + R`, ou Xbox Game Bar).
- Teste o áudio antes de gravar tudo — ruído de fundo é o erro mais comum.
- Se quiser mais detalhe técnico para estudo ou perguntas da banca, consulte `roteiro_video.md` (versão longa) e os teleprompters correspondentes.
