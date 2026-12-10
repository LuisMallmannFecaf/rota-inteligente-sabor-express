# 🛵 Rota Inteligente: Otimização de Entregas com Algoritmos de IA

Projeto desenvolvido para a disciplina **Artificial Intelligence Fundamentals**, aplicando fundamentos clássicos de Inteligência Artificial — **representação em grafos, algoritmos de busca informada e não informada (`A*`, `BFS`, `DFS`) e aprendizado não supervisionado (`K-Means`)** — para solucionar gargalos logísticos da empresa local de delivery **Sabor Express**.

---

## 📋 1. Descrição do Problema e Objetivos

### Contexto

A **Sabor Express** atua na região central da cidade e enfrenta severos gargalos operacionais durante os horários de pico (almoço e jantar). Atualmente, a definição de percursos é feita de forma manual e empírica pelos entregadores, resultando em:

- Rotas ineficientes e cruzamento desnecessário entre bairros;
- Atrasos recorrentes na entrega dos alimentos;
- Aumento no consumo de combustível e desgaste da frota;
- Queda na satisfação dos clientes e perda de competitividade.

### Objetivos do Projeto

1. **Modelar a malha urbana** como um grafo ponderado e direcionado, incorporando distância física, sentidos de via (mão única/dupla) e fatores de congestionamento em horários de pico.
2. **Segmentar pedidos em zonas eficientes** usando **K-Means** quando há alta demanda simultânea, dividindo a carga de trabalho entre os entregadores disponíveis.
3. **Calcular rotas ótimas** entre múltiplos pontos de entrega utilizando o algoritmo **A\***, comparando seu desempenho frente às buscas cegas **BFS** e **DFS**.
4. **Avaliar métricas técnicas e de negócio** (custo ponderado, quilometragem, combustível, tempo estimado e nós expandidos) para embasar a tomada de decisão.

---

## 🧠 2. Abordagem Adotada e Fundamentação

A arquitetura da solução divide o problema complexo de roteamento de veículos (_Vehicle Routing Problem - VRP_) em duas etapas complementares, inspiradas em referências reais da indústria logística:

1. **Clusterização de Demanda (`K-Means`):** Inspirado nas estratégias de análise de território e agrupamento descritas nos estudos da **Kardinal.ai** e em abordagens híbridas de _Clustering + Otimização_, os pedidos ativos são agrupados geograficamente em $k$ clusters (onde $k$ corresponde ao número de entregadores disponíveis). Isso garante que cada entregador atenda uma micro-região coesa.
2. **Roteamento Heurístico Intra-Cluster (`A*` + Vizinho Mais Próximo):** Assim como o sistema **ORION da UPS** utiliza heurísticas sobre grafos viários para evitar trechos congestionados e conversões ineficientes, cada entregador parte da sede (`N0`), visita sequencialmente os pedidos da sua zona pelo menor custo ponderado calculado via **A\*** e retorna à base.

### Modelagem Matemática do Grafo

- **Grafo:** $G = (V, E)$, com $\vert{}V\vert{} = 15$ nós (1 sede + 14 pontos/interseções) e arestas direcionadas que respeitam vias de mão única (ex.: trecho `N1 -> N6` com penalidade distinta de `N6 -> N1`).
- **Peso das Arestas:**
  $$w(u, v) = d(u, v) \times \alpha_{\text{pico}}$$
  Onde $d(u, v)$ é a distância em quilômetros e $\alpha_{\text{pico}} \ge 1.0$ representa o fator de congestionamento da via no horário de pico.
- **Função de Avaliação do A\*:**
  $$f(n) = g(n) + h(n)$$
  Onde $g(n)$ é o custo real acumulado até o nó $n$ e $h(n) = \sqrt{(x_n - x_{\text{destino}})^2 + (y_n - y_{\text{destino}})^2}$ é a distância euclidiana. Como a distância em linha reta nunca superestima a distância viária multiplicada por $\alpha_{\text{pico}} \ge 1.0$, a heurística é **admissível**, garantindo a otimalidade do caminho encontrado.

---

## 🗺️ 3. Diagrama do Grafo e Agrupamento

O diagrama abaixo é gerado automaticamente pela execução do código (`src/main.py`) e ilustra a topologia da região central, a sede da **Sabor Express (`N0`)**, os pedidos ativos divididos em **3 zonas pelo K-Means** e seus respectivos centroides:

![Grafo Urbano e Zonas K-Means](docs/grafo_clusters_kmeans.png)

---

## ⚙️ 4. Algoritmos Utilizados

| Algoritmo        | Categoria                          | Função no Sistema                       | Características Principais                                                                            |
| :--------------- | :--------------------------------- | :-------------------------------------- | :---------------------------------------------------------------------------------------------------- |
| **K-Means**      | Aprendizado Não Supervisionado     | Divisão dos pedidos em zonas de entrega | Minimiza a variância espacial (inércia) intra-cluster, equilibrando a área de atuação por entregador. |
| **A\* (A-Star)** | Busca Informada (Heurística)       | Cálculo do menor caminho entre pontos   | Combina custo real acumulado e distância euclidiana; encontra o caminho ótimo expandindo menos nós.   |
| **BFS**          | Busca Não Informada (Largura)      | Baseline comparativo                    | Encontra o caminho com menor número de arestas, mas ignora pesos de distância e trânsito.             |
| **DFS**          | Busca Não Informada (Profundidade) | Baseline comparativo                    | Explora ramos profundamente com baixo uso de memória, mas gera rotas longas e subótimas.              |

---

## 📊 5. Análise de Resultados e Comparação

Os experimentos foram executados simulando **9 pedidos simultâneos** em horário de pico atendidos por **3 entregadores**:

![Comparação de Desempenho entre Algoritmos](docs/comparacao_algoritmos.png)

### Principais Conclusões da Análise

- **Eficiência de Rota (`A*` vs. `BFS` e `DFS`):** O **A\*** obteve o menor **custo ponderado no pico**, pois desvia automaticamente de vias com alto `peak_factor` (como o gargalo `N1 -> N6` de fator `2.0`). O **BFS** escolhe caminhos com menos cruzamentos mesmo que passem por avenidas engarrafadas, enquanto o **DFS** produz desvios extensos por não avaliar custos.
- **Impacto do `K-Means`:** Comparado ao cenário sem agrupamento (um único fluxo sequencial cruzando toda a região central), a combinação **K-Means + A\*** reduz significativamente a quilometragem total percorrida, o gasto com combustível e o tempo médio de espera do cliente.
- **Esforço Computacional:** Em um grafo urbano de 15 nós, os tempos de execução ficam abaixo de 1 milissegundo para todos os algoritmos; contudo, a heurística do **A\*** reduz a expansão desnecessária de vértices, fator decisivo para escalar a solução para mapas municipais inteiros.

### Limitações Encontradas e Sugestões de Melhoria

1. **Número fixo de clusters ($k$):** O K-Means exige definir previamente a quantidade de entregadores. _Melhoria:_ Implementar o **Método do Cotovelo (Elbow Method)** ou **DBSCAN** para ajustar zonas dinamicamente conforme o volume de pedidos e lidar com entregas isoladas (_outliers_).
2. **Capacidade da bag térmica:** O agrupamento atual considera apenas proximidade geográfica, podendo gerar clusters com muitos pedidos para um único entregador. _Melhoria:_ Adotar **K-Means com restrição de capacidade** ou Programação Linear Inteira Mista (**MILP**).
3. **Pesos estáticos por turno:** Os fatores de pico são pré-configurados no CSV. _Melhoria:_ Integrar APIs de tráfego em tempo real e técnicas de **Aprendizado por Reforço (RL)** para atualizar os pesos das arestas continuamente.

---

## 🚀 6. Como Executar o Projeto

### Pré-requisitos

- Python 3.9 ou superior instalado.

### Passo a Passo

1. Clone este repositório:
   ```bash
   git clone [https://github.com/seu-usuario/rota-inteligente-sabor-express.git](https://github.com/seu-usuario/rota-inteligente-sabor-express.git)
   cd rota-inteligente-sabor-express
   ```
