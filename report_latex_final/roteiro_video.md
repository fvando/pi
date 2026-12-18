# Roteiro do vídeo de apresentação
## Alocação de Motoristas a Rotas Orientada por Risco

Duração alvo: a disciplina pede um **pitch de 3 a 7 minutos (sugerido ~5 min)** para o foco empreendedor — não um vídeo-aula técnico. Falas são sugestões — ajuste ao seu jeito de falar, não precisa ler literalmente. Este roteiro, lido por completo, fica em torno de 9–10 minutos — mais detalhado de propósito, para servir também como referência técnica sua. Use as marcações **[CORTAR SE FOR LONGO]** para aproximar dos ~5 minutos do pitch na hora de gravar.

---

### 1. Abertura (30s)

> "Olá, meu nome é Francisco Vando Carneiro Moreira, sou aluno da Especialização em Ciência de Dados da UTFPR. Este é o projeto integrador 'Alocação de Motoristas a Rotas Orientada por Risco: Combinando Visão Computacional e Otimização Combinatória'.
>
> Em resumo: um sistema de apoio à decisão que usa visão computacional para estimar o risco de fadiga ou distração de um motorista, otimização combinatória para decidir qual motorista vai para qual rota minimizando esse risco, e um modelo de linguagem local que explica essa decisão para o gestor de frota."

**[Tela: capa/título ou o PDF do relatório aberto na primeira página]**

---

### 2. Problema e justificativa (1 min)

> "O mercado de monitoramento de risco do motorista é consolidado e tem vários fornecedores relevantes: Mobileye, com câmeras de estrada e de cabine para pontuação do motorista; Seeing Machines, especializado em fadiga e distração por câmera interna dedicada; Lytx e SmartDrive, que combinam vídeo com pontuação comportamental e coaching por IA; Samsara, com dashcams que emitem alertas em tempo real; Netradyne, que pontua o dia de condução completo; e Motive, que combina dashcam com um módulo de despacho de rotas.
>
> Todas essas soluções são boas em captar e pontuar o risco do motorista via câmera. Mas nenhuma delas integra esse escore diretamente na decisão de alocação motorista-rota: a pontuação vira alerta, coaching, ou relatório de compliance, mas a escala de quem vai para qual rota continua manual, ou baseada só em critérios operacionais como distância e disponibilidade.
>
> Essa lacuna conecta diretamente com minha experiência profissional em alocação de recursos e logística, e com pesquisa acadêmica anterior minha em otimização de jornadas de motoristas e alocação de veículos sob regulação europeia. A proposta aqui é fechar esse ciclo: usar o risco percebido como entrada do próprio motor de otimização, e explicar a decisão resultante em linguagem natural para o gestor."

**[Tela: Seção "Principais Concorrentes" do relatório, ou um slide simples com os nomes dos concorrentes]**

> **[CORTAR SE FOR LONGO]** "Além dos concorrentes comerciais, também mapeei a literatura acadêmica relacionada: trabalhos sobre detecção de distração e sonolência por redes convolucionais, sobre modelagem de roteirização de veículos sem sinais de risco comportamental, sobre uso de LLMs para narrar decisões algorítmicas, e sobre observabilidade em microsserviços. A lacuna que fica é sempre a mesma: ninguém une essas três camadas — percepção de risco, otimização da alocação e explicação em linguagem natural — num único fluxo."

---

### 3. Arquitetura (1–2 min)

> "A arquitetura tem três serviços de backend, orquestrados por um API Gateway, mais uma interface web em React para o gestor de frota. Toda essa stack roda containerizada via Docker e Docker Compose — API Gateway, os três serviços de backend, MLflow, Ollama e Seq sobem juntos com um único comando, o que facilita tanto a demonstração quanto uma futura implantação em produção."

**[Tela: Figura 1 — diagrama de arquitetura]**

> "O Perception Service recebe uma imagem do motorista e retorna um score de risco e uma categoria — normal, distraído ou sonolento — usando uma rede MobileNetV2 com transfer learning.
>
> O Allocation Service resolve o problema de atribuição motorista-rota usando o solver CP-SAT do Google OR-Tools, minimizando o risco agregado da operação.
>
> O Explanation Service usa um modelo de linguagem rodando localmente via Ollama para traduzir essa alocação em uma explicação em português para o gestor."

**[Tela: Figura 2 — diagrama de sequência]**

> **[CORTAR SE FOR LONGO]** "Todo o fluxo de uma requisição de alocação está resumido neste diagrama de sequência: o frontend chama o API Gateway, que aciona o Allocation Service com os dados de motoristas e rotas, e depois o Explanation Service para gerar a narrativa, retornando tudo junto para a tela."

---

### 4. Demo ao vivo (2–2,5 min) — a parte mais importante

**[Tela: compartilhar a tela do navegador em `localhost:9080`]**

> "Vamos ver o sistema funcionando de verdade, não só a arquitetura no papel."

- Mostrar o **dashboard geral**: "Aqui temos os motoristas monitorados, o risco alto do dia, as ocorrências dos últimos 7 dias, e este card aqui mostra o status do modelo de percepção — ele já está rodando a CNN treinada, versão 9, registrada no MLflow, com acurácia de validação de 0,88. Posso clicar aqui para ver o registro completo no MLflow."

  *(opcional: clicar no link "Ver no MLflow" e mostrar rapidamente a tela do MLflow)*

- Mostrar o **toggle de idioma** (PT/EN) no canto superior direito: "A interface também tem suporte a inglês — ao trocar, tanto os textos da tela quanto a explicação gerada pelo LLM passam a ser retornados em inglês, propagando o idioma escolhido até o backend."

- Mostrar o **mapa de ocorrências de risco**: "Este mapa agrega geograficamente as ocorrências de risco simuladas, permitindo ao gestor identificar regiões de maior concentração."

- Clicar em **"Gerar alocação do dia"**: "Agora vou gerar uma alocação real. Isso aciona o fluxo completo que vimos no diagrama de sequência: otimização via CP-SAT e depois a explicação via LLM local, que leva cerca de 45 segundos rodando em CPU."

  *(pode cortar a edição aqui para não deixar o vídeo parado esperando)*

- Mostrar o **resultado**: "Aqui está a alocação sugerida — motorista, rota, risco naquela rota — e, abaixo, a explicação gerada pelo LLM, justificando em linguagem natural por que cada motorista foi direcionado àquela rota."

---

### 5. Por trás da tela: como cada serviço funciona (1–2 min)

> "Rapidamente, o que acontece tecnicamente em cada módulo:
>
> No Perception Service, usei a MobileNetV2 como arquitetura base. É uma CNN leve, pensada para rodar com poucos recursos computacionais — usa convoluções separáveis em profundidade e blocos residuais invertidos, o que reduz bastante o número de parâmetros comparado a redes tradicionais como VGG ou ResNet, sem perder muita acurácia. Isso importa aqui por dois motivos: o Perception Service roda em CPU, sem GPU dedicada, então uma rede mais pesada aumentaria a latência; e o volume de dados de treino que eu tinha disponível é pequeno para os padrões de visão computacional, então fazer transfer learning sobre um modelo leve já pré-treinado na ImageNet faz mais sentido do que treinar uma rede grande do zero.
>
> A imagem é redimensionada para 224 por 224, normalizada, e passa pela MobileNetV2 com as camadas convolucionais congeladas — só a última camada de classificação foi treinada. Essa é provavelmente a razão pela qual precisei de um volume de dados maior, a base State Farm, para chegar numa acurácia de validação consistente. O score de risco é a probabilidade complementar da classe 'normal'. Quando ainda não havia modelo treinado, o sistema usava uma heurística baseada em hash da imagem, só para manter a API funcional de ponta a ponta — isso é reportado de forma transparente pelo endpoint de status, nunca apresentado como predição real.
>
> No Allocation Service, cada par motorista-rota vira uma variável binária no CP-SAT. As restrições garantem que cada motorista recebe exatamente uma rota, e cada rota no máximo um motorista. O custo de cada par combina o score de risco do motorista com o peso de criticidade da rota e a distância. A função objetivo minimiza a soma desses custos.
>
> No Explanation Service, os dados da alocação viram um prompt — em português ou inglês, dependendo do idioma escolhido na interface — enviado ao modelo Llama 3.2 local via Ollama, com instrução explícita de não inventar dados além dos fornecidos. Se o Ollama estiver indisponível, existe um fallback determinístico que garante que o fluxo principal nunca quebra por causa da camada de explicação."

> **[CORTAR SE FOR LONGO]** "Também vale mostrar a camada de observabilidade: os quatro serviços de backend enviam logs estruturados para o Seq, onde montei um dashboard operacional com volume de eventos por serviço, erros e latência do LLM ao longo do tempo — isso torna o pipeline auditável em produção, não só logado em texto no console."

**[Tela: pode mostrar rapidamente a Tabela de endpoints OpenAPI/Swagger, o código de um dos serviços, ou o dashboard do Seq]**

---

### 6. Resultados e limitações (1 min)

> "É importante ser transparente sobre o estágio atual. O classificador de risco passou por seis execuções de treino ao longo do desenvolvimento, registradas no MLflow. As três primeiras, sobre uma amostra pequena de 104 imagens cobrindo só 2 das 3 classes, serviram para estabilizar o próprio pipeline — e a acurácia de 100% que aparece ali é só um artefato do conjunto de teste pequeno, não uma medida confiável. Nas execuções seguintes, já com as 3 classes de risco do projeto sobre uma amostra maior, a acurácia ficou mais realista, entre 0,55 e 0,61.
>
> O salto de qualidade veio na última execução, treinando sobre um subconjunto balanceado de quase 2700 imagens da base pública State Farm Distracted Driver Detection — a acurácia de validação subiu para 0,88. Vale uma ressalva importante aqui: essa base não tem uma classe nativa de sonolência, então mapeei duas categorias de distração mais prolongada — mexer no banco de trás e cabelo ou maquiagem — como um proxy aproximado para a classe sonolento. Fiz um diagrama específico no relatório ilustrando esse mapeamento das 10 classes originais da base para as 3 classes de risco do projeto, destacando em vermelho justamente essa relação de proxy. É uma limitação metodológica que deixo explícita visualmente e no texto; um rótulo real de sonolência, e o treinamento sobre a base completa de 22 mil imagens, são os próximos passos naturais."

> **[CORTAR SE FOR LONGO]** "Já os módulos de otimização, explicação, observabilidade, a integração via Docker e a interface web — incluindo o suporte a dois idiomas — estão implementados e funcionais de ponta a ponta. Não são protótipos conceituais: é o que acabei de mostrar rodando."

**[Tela: diagrama de mapeamento das 10 classes da State Farm para as 3 classes de risco do projeto, no relatório]**

**[Tela: seção de referências bibliográficas do relatório, mostrando as citações das 3 bases de dados públicas usadas (State Farm, Driver Drowsiness Dataset e Driver Behavior Dataset v1)]**

---

### 7. Encerramento (30s)

> "Em termos de modelo de negócio, a proposta é um SaaS licenciado por motorista monitorado, voltado a empresas de logística que já têm ou estão implantando câmeras de cabine — com um cliente-piloto inicial dentro do ecossistema onde já atuo profissionalmente.
>
> Com isso encerro a apresentação. Obrigado."

**[Tela: última página do relatório ou slide de agradecimento]**

---

## Dicas de gravação

- **A disciplina pede um pitch, não uma aula técnica.** Para o foco empreendedor, o formato oficial é "Pitch: de 3 a 7 minutos, sugere-se um tempo próximo a 5 minutos". Este roteiro é intencionalmente mais completo (cobre tudo o que está no relatório, útil também como seu material de estudo/referência) — na hora de gravar, retire os trechos marcados **[CORTAR SE FOR LONGO]** para aproximar dos ~5 minutos, priorizando você aparecendo, o problema de negócio e a demo funcionando.
- Sobre vídeo vs. apresentação de slides: a norma não exige slides — falar com a tela/demo compartilhada, como este roteiro já propõe, atende ao critério N6 (Vídeo/apresentação) perfeitamente, e tem a vantagem de mostrar a aplicação rodando de verdade, o que slides não fazem.
- Mostre seu rosto pelo menos na abertura e no encerramento (webcam em canto da tela, ou corte para câmera) — ajuda a avaliação a associar o pitch a você, mesmo que o restante seja tela compartilhada.
- Grave a demo (seção 4) **primeiro e separadamente**, em tela cheia do navegador, sem narração ao vivo — narre depois por cima do vídeo, ou grave narrando mas edite os cortes de espera do LLM (~45s) para não arrastar.
- Use OBS Studio (gratuito) para gravar tela + áudio, ou o gravador de tela nativo do Windows (`Win + Alt + R` com uma janela em foco, ou Xbox Game Bar).
- Teste o áudio antes de gravar tudo — ruído de fundo é o erro mais comum.
- O relatório técnico (PT e EN) está em 15 páginas, dentro do limite da disciplina (6–15 páginas); se for mostrar o PDF na tela durante a gravação, use a versão mais recente em `report_latex_final/main.pdf` (ou `main_en.pdf`).
