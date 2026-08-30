## Visão geral do projeto

Este projeto é uma **plataforma adaptativa de estudos para certificações de tecnologia**, criada para ajudar usuários a se prepararem para diferentes certificações por meio de perguntas e acompanhamento contínuo do desempenho.

A plataforma deve permitir trabalhar com certificações de diferentes empresas e provedores, como:

* AWS
* Microsoft Azure
* Databricks
* Outros provedores de tecnologia

O objetivo não é criar apenas um banco tradicional de perguntas. A aplicação deve construir um **histórico de conhecimento do usuário** e utilizar esse histórico para personalizar as próximas sessões de estudo.

A plataforma deve identificar:

* Quais assuntos o usuário possui maior dificuldade.
* Quais assuntos possuem melhor desempenho.
* Quais perguntas são respondidas incorretamente com frequência.
* Quais perguntas foram respondidas recentemente.
* Quais perguntas já estão prontas para uma nova revisão.
* Quais assuntos devem aparecer com maior frequência nas próximas sessões.

---

## Jornada principal do usuário

O fluxo principal esperado é:

```text
Usuário
   ↓
Cadastro / Login
   ↓
Seleção do provedor
   ↓
Seleção da certificação
   ↓
Sessão de estudos
   ↓
Responder perguntas
   ↓
Registrar respostas
   ↓
Atualizar histórico de desempenho
   ↓
Analisar desempenho
   ├── Assuntos com dificuldade
   ├── Assuntos com bom desempenho
   ├── Perguntas recorrentes com erro
   ├── Perguntas recentemente respondidas
   └── Perguntas prontas para revisão
   ↓
Gerar próxima sessão personalizada
```

O usuário deve poder selecionar uma ou mais certificações para estudar.

---

## Modelo das perguntas

Cada pergunta deve possuir, no mínimo:

* Enunciado.
* Opções de resposta.
* Resposta correta.
* Tema principal.
* Certificação relacionada.
* Provedor relacionado.
* Nível de dificuldade, quando disponível.
* Explicação da resposta correta, quando disponível.

As perguntas devem estar relacionadas a uma certificação e a um ou mais temas.

A estrutura deve permitir adicionar novos provedores e certificações sem necessidade de alterar a arquitetura principal da aplicação.

### Exemplo conceitual

```text
Provedor
   └── Certificação
         └── Tema
               └── Pergunta
                     ├── Opção A
                     ├── Opção B
                     ├── Opção C
                     └── Opção D
```

---

## Histórico de respostas

Cada resposta enviada pelo usuário deve ser armazenada.

O histórico não deve representar apenas se uma pergunta foi respondida ou não.

Cada tentativa deve permitir identificar, quando aplicável:

* Qual usuário respondeu.
* Qual pergunta foi respondida.
* Qual resposta foi selecionada.
* Se a resposta estava correta.
* Quando a pergunta foi respondida.
* Quantas vezes a pergunta já foi respondida.
* Quantas vezes o usuário acertou.
* Quantas vezes o usuário errou.
* Última vez em que a pergunta foi respondida.
* Desempenho histórico da pergunta.
* Tema relacionado.
* Certificação relacionada.

**O histórico deve ser preservado.**

Uma nova tentativa não deve sobrescrever as tentativas anteriores.

---

## Personalização do estudo

A principal característica da aplicação é utilizar o histórico de respostas para adaptar as próximas sessões.

O sistema deve construir progressivamente uma visão do conhecimento do usuário.

Por exemplo:

```text
Certificação
    ↓
Temas
    ↓
Desempenho por tema
    ↓
Desempenho por pergunta
    ↓
Histórico de respostas
    ↓
Tempo desde a última resposta
    ↓
Prioridade de revisão
    ↓
Próximas perguntas
```

O sistema deve conseguir identificar situações como:

> O usuário possui bom desempenho em armazenamento, mas apresenta dificuldade em redes.

Nesse caso, as próximas sessões devem aumentar a presença de perguntas relacionadas a redes, sem necessariamente excluir completamente os demais temas.

---

## Seleção das perguntas

A seleção de perguntas é uma das principais regras de negócio da aplicação.

**Não utilizar seleção puramente aleatória como comportamento principal.**

A seleção deve considerar o histórico do usuário.

### Perguntas que devem receber maior prioridade

* Perguntas respondidas incorretamente recentemente.
* Perguntas que o usuário erra com frequência.
* Perguntas relacionadas a temas com baixo desempenho.
* Perguntas que estão há algum tempo sem ser revisadas.
* Perguntas consideradas importantes para a certificação.
* Perguntas que precisam ser reforçadas de acordo com o histórico.

### Perguntas que devem receber menor prioridade

* Perguntas respondidas corretamente recentemente.
* Perguntas respondidas corretamente várias vezes.
* Temas nos quais o usuário apresenta desempenho consistente.

Entretanto, **uma pergunta respondida corretamente não deve desaparecer permanentemente**.

Ela deve voltar depois de determinado período para verificar se o conhecimento foi mantido.

---

## Revisão espaçada

A aplicação deve evoluir para utilizar um mecanismo de **revisão espaçada**.

Conceitualmente:

```text
Pergunta nova
      ↓
Usuário responde
      ↓
Acertou?
 ┌────┴────┐
Não       Sim
 ↓          ↓
Revisar    Aumentar
mais cedo  intervalo
             ↓
        Nova revisão
```

Quanto melhor for o histórico de acertos, maior pode ser o intervalo até a próxima revisão.

Quanto maior for a dificuldade apresentada pelo usuário, menor deve ser o intervalo.

A lógica de cálculo desse intervalo deve ficar isolada em um módulo ou serviço próprio, permitindo sua evolução sem alterar a interface da aplicação.

---

## Sessões de estudo

Uma sessão de estudo representa um conjunto de perguntas selecionadas para um usuário.

A geração da sessão deve considerar:

1. Certificação selecionada.
2. Perguntas disponíveis.
3. Histórico do usuário.
4. Desempenho por tema.
5. Desempenho por pergunta.
6. Última vez em que cada pergunta foi respondida.
7. Prioridade de revisão.
8. Distribuição adequada entre os temas.

Exemplo conceitual:

```text
Certificação selecionada
          ↓
Buscar perguntas disponíveis
          ↓
Consultar histórico do usuário
          ↓
Calcular desempenho
          ↓
Calcular prioridade
          ↓
Aplicar regras de revisão
          ↓
Selecionar perguntas
          ↓
Criar sessão
```

A lógica de geração de sessões deve ser independente da camada de interface e da camada de persistência.

---

## Estrutura de dados

O domínio deve separar informações de configuração das informações geradas pela interação do usuário.

### Entidades de conteúdo

Representam o conteúdo das certificações:

* Provedor.
* Certificação.
* Tema.
* Pergunta.
* Opção de resposta.

### Entidades de interação

Representam a utilização da plataforma:

* Usuário.
* Certificações selecionadas pelo usuário.
* Sessão de estudo.
* Resposta do usuário.
* Histórico de respostas.
* Desempenho.
* Informações de revisão.

Evitar duplicar informações das perguntas dentro do histórico de respostas sem uma justificativa clara.

Preferir relacionamentos entre entidades e estruturas normalizadas.

---

## Princípios de arquitetura

A aplicação deve manter uma separação clara entre:

* Interface / apresentação.
* Autenticação.
* Regras de negócio.
* Gerenciamento de perguntas.
* Gerenciamento de certificações.
* Geração de sessões.
* Análise de desempenho.
* Algoritmo de personalização.
* Persistência / banco de dados.

As regras de negócio não devem ficar diretamente dentro de componentes de interface.

Consultas ao banco de dados também não devem conter regras complexas de negócio quando essas regras puderem ser representadas por serviços ou módulos de domínio.

A lógica de:

* seleção de perguntas;
* cálculo de desempenho;
* priorização;
* revisão espaçada;
* geração de sessões;

deve ser testável de forma independente.

---

## Extensibilidade

A arquitetura deve permitir adicionar novos provedores e certificações sem grandes alterações no código.

Por exemplo:

```text
Provedores
├── AWS
│   ├── Certification A
│   └── Certification B
│
├── Azure
│   ├── Certification A
│   └── Certification B
│
├── Databricks
│   ├── Certification A
│   └── Certification B
│
└── Novo provedor
    └── Nova certificação
```

Adicionar uma nova certificação deve ser principalmente uma operação de **cadastro de conteúdo**, e não uma alteração estrutural da aplicação.

Evitar criar regras específicas como:

```text
if provider == "AWS":
    ...
```

quando o comportamento puder ser tratado de forma genérica através do modelo de domínio.

---

## Processo de desenvolvimento

Antes de implementar uma nova funcionalidade:

1. Analise a estrutura atual do projeto.
2. Identifique os arquivos e módulos relacionados.
3. Entenda os padrões já utilizados.
4. Verifique se existe alguma implementação semelhante.
5. Antes de mudanças arquiteturais relevantes, apresente o plano e as possíveis alternativas.
6. Prefira reutilizar abstrações existentes.
7. Faça a menor alteração coerente necessária.
8. Atualize ou crie testes relacionados à funcionalidade.
9. Verifique se funcionalidades existentes continuam funcionando.
10. Só depois considere refatorações ou otimizações adicionais.

Não realizar grandes alterações arquiteturais sem avaliar previamente o impacto.

---

## Regras importantes para implementação

* Priorizar simplicidade e manutenibilidade.
* Evitar complexidade desnecessária.
* Não duplicar regras de negócio.
* Não adicionar dependências sem uma justificativa clara.
* Não implementar lógica específica de uma certificação quando ela puder ser genérica.
* Preservar o histórico de respostas.
* Nunca substituir tentativas anteriores por uma nova resposta.
* Não apagar histórico de desempenho quando o usuário alterar suas certificações.
* Manter a lógica de personalização independente da interface.
* Projetar o sistema considerando crescimento da quantidade de perguntas e usuários.
* Evitar implementar funcionalidades futuras antes que sejam solicitadas.
* Priorizar primeiro um núcleo funcional, simples e bem estruturado.

---

## Testes

Os testes devem priorizar as regras de negócio mais importantes.

Principalmente:

* Avaliação de respostas.
* Registro de respostas.
* Preservação do histórico.
* Cálculo de desempenho por pergunta.
* Cálculo de desempenho por tema.
* Cálculo de desempenho por certificação.
* Priorização de perguntas.
* Cálculo de revisão.
* Geração de sessões personalizadas.

Alterações no algoritmo de seleção de perguntas devem possuir testes para diferentes cenários de desempenho.

Exemplos de cenários:

```text
Usuário nunca respondeu à pergunta
Usuário acertou recentemente
Usuário errou recentemente
Usuário erra frequentemente
Usuário acertou várias vezes
Pergunta está há muito tempo sem revisão
Tema possui baixo desempenho
Tema possui alto desempenho
```

---

## Evolução futura

A arquitetura deve permitir, futuramente, a implementação de recursos como:

* Novos provedores.
* Novas certificações.
* Diferentes níveis de dificuldade.
* Revisão espaçada avançada.
* Planos de estudo personalizados.
* Dashboard de desempenho.
* Evolução histórica do usuário.
* Recomendações de estudo.
* Explicações detalhadas das respostas.
* Administração de perguntas.
* Importação de bancos de questões.
* Classificação automática de perguntas.
* Geração de perguntas utilizando IA.

Esses recursos **não devem ser implementados antecipadamente**.

A prioridade atual é construir uma base simples, modular e confiável para:

```text
Cadastro
   ↓
Certificação
   ↓
Perguntas
   ↓
Respostas
   ↓
Histórico
   ↓
Desempenho
   ↓
Personalização
```

---

## Princípio central do projeto

A aplicação deve evoluir de um simples **banco de perguntas** para um **sistema adaptativo de aprendizado**.

Toda decisão de arquitetura deve considerar essa evolução.

O objetivo final é que o sistema não apenas pergunte:

> "Qual pergunta devo mostrar?"

Mas seja capaz de responder:

> **"Qual é a pergunta mais útil para este usuário responder agora, considerando tudo o que ele já respondeu?"**
