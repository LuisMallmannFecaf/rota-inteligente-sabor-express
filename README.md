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

1. **Clusterização de Demanda (`K-Means`):** Inspirado nas estratégias de análise de território e agrupamento descritas nos estudos da **Kardinal.ai** e em abordagens híbridas de _Clustering + Otimização_, os pedidos ativos são agrupados geograficamente em $k$ clusters (onde $k = 3$ corresponde ao número de entregadores disponíveis). Isso garante que cada entregador atenda uma micro-região coesa.
2. **Roteamento Heurístico Intra-Cluster (`A*` + Vizinho Mais Próximo):** Assim como o sistema **ORION da UPS** utiliza heurísticas sobre grafos viários para evitar trechos congestionados e conversões ineficientes, cada entregador parte da sede (`N0`), visita sequencialmente os pedidos da sua zona pelo menor custo ponderado calculado via **A\*** e retorna à base.

### Modelagem Matemática do Grafo

- **Grafo:** $G = (V, E)$, com $\vert{}V\vert{} = 15$ nós (`N0` sede + 14 pontos/interseções) e arestas direcionadas que respeitam vias de mão única (ex.: trecho `N1 -> N6` com penalidade de pico `2.0`, distinta de `N6 -> N1` com fator `1.2`).
- **Peso das Arestas:**
  $$w(u, v) = d(u, v) \times \alpha_{\text{pico}}$$
  Onde $d(u, v)$ é a distância em quilômetros e $\alpha_{\text{pico}} \ge 1.0$ representa o fator de congestionamento da via no horário de pico.
- **Função de Avaliação do A\*:**
  $$f(n) = g(n) + h(n)$$
  Onde $g(n)$ é o custo real acumulado até o nó $n$ e $h(n) = \sqrt{(x_n - x_{\text{destino}})^2 + (y_n - y_{\text{destino}})^2}$ é a distância euclidiana. Como a distância em linha reta nunca superestima a distância viária multiplicada por $\alpha_{\text{pico}} \ge 1.0$, a heurística é **admissível**, garantindo a otimalidade do caminho encontrado.

---

## 🗺️ 3. Diagrama do Grafo e Agrupamento

O diagrama abaixo é gerado automaticamente pela execução do código (`src/main.py`) e ilustra a topologia da região central, a sede da **Sabor Express (`N0`)**, os 9 pedidos ativos divididos em **3 zonas pelo K-Means** (`Inércia: 25.01`) e seus respectivos centroides:

![Grafo Urbano e Zonas K-Means](docs/grafo_clusters_kmeans.png)

### Zonas Geradas pelo K-Means ($k = 3$)

- **Zona 1 (Entregador 1):** `['N7', 'N8', 'N9', 'N14']` — Setor Leste/Sudeste
- **Zona 2 (Entregador 2):** `['N11', 'N12']` — Setor Sudoeste
- **Zona 3 (Entregador 3):** `['N2', 'N3', 'N4']` — Setor Norte/Noroeste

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

Os experimentos foram executados simulando **9 pedidos simultâneos** (`P01` a `P09`) em horário de pico atendidos por **3 entregadores**:

![Comparação de Desempenho entre Algoritmos](docs/comparacao_algoritmos.png)

### Tabela Comparativa Final (Todas as Zonas — Horário de Pico)

| Algoritmo | Distância Total (km) | Custo Ponderado (Pico) | Tempo Acumulado Frota (min) | Custo Combustível (R$) | Nós Expandidos | Tempo Execução (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **A\* (Heurístico)** | **37,40 km** | **51,96** | **103,9 min** | **R$ 6,52** | **36** | 0,1495 ms |
| **BFS (Largura)** | 38,20 km | 53,55 | 107,1 min | R$ 6,66 | 64 | **0,0809 ms** |
| **DFS (Profundidade)** | 49,90 km | 69,18 | 138,4 min | R$ 8,70 | 68 | 0,1347 ms |

### Rotas Detalhadas Obtidas com `A*`
* **Zona 1 (Entregador 1):** `N0 -> N13 -> N9 -> N8 -> N14 -> N7 -> N14 -> N6 -> N1 -> N0` (`14,7 km` | Custo Pico: `20,78` | `16` nós expandidos)
* **Zona 2 (Entregador 2):** `N0 -> N5 -> N12 -> N11 -> N10 -> N0` (`11,1 km` | Custo Pico: `14,39` | `10` nós expandidos)
* **Zona 3 (Entregador 3):** `N0 -> N5 -> N4 -> N3 -> N2 -> N1 -> N0` (`11,6 km` | Custo Pico: `16,79` | `10` nós expandidos)

### Análise de Eficiência Operacional e Computacional
* **Qualidade de Rota (`A*` vs. `BFS` e `DFS`):** O **A\*** atingiu o menor custo ponderado no pico (`51,96`), economizando **24,9%** em custo operacional e **25,1%** em combustível frente ao **DFS** (`69,18`), além de superar o **BFS** (`53,55`). Enquanto o **BFS** prioriza caminhos com menor número de esquinas mesmo quando atravessam vias engarrafadas (como ocorreu na Zona 1 via `N2`), o **A\*** pondera distância e fator de pico para encontrar o trajeto realmente mais rápido.
* **Eficiência de Busca (`Nós Expandidos` vs. `Tempo de Execução`):**
  * **Poda do espaço de busca:** Graças à heurística euclidiana admissível $h(n)$, o **A\*** expandiu apenas **36 nós** no total — uma redução de **43,8%** em relação ao **BFS** (`64` nós) e de **47,1%** frente ao **DFS** (`68` nós).
  * **Trade-off de tempo em grafos pequenos:** Embora tenha visitado quase metade dos vértices, o **A\*** registrou `0,1495 ms` contra `0,0809 ms` do **BFS**. Isso ocorre porque, em um grafo reduzido de 15 nós, o custo fixo de manter uma fila de prioridade (`heapq`) e calcular distâncias euclidianas ($O(\log V)$ por inserção) supera o custo de uma fila FIFO simples ($O(1)$) do **BFS**. Em malhas urbanas reais com milhares de vértices, porém, a economia de **43,8% na expansão de nós** torna o **A\*** drasticamente mais rápido e escalável.
* **Impacto do `K-Means` no SLA de Entrega:** A segmentação em 3 zonas permite que os entregadores atuem em paralelo. Assim, o tempo máximo de ciclo de um entregador cai para **~41,6 minutos** (Zona 1), evitando atrasos acumulados e preservando a qualidade térmica dos alimentos.

### Limitações Encontradas e Sugestões de Melhoria
1. **Número fixo de clusters ($k$):** O K-Means exige definir previamente a quantidade de entregadores. *Melhoria:* Implementar o **Método do Cotovelo (Elbow Method)** ou **DBSCAN** para ajustar zonas dinamicamente conforme o volume de pedidos e lidar com entregas isoladas (*outliers*).
2. **Capacidade da bag térmica:** O agrupamento atual considera apenas proximidade geográfica (resultando em 4 pedidos na Zona 1 contra 2 na Zona 2). *Melhoria:* Adotar **K-Means com restrição de capacidade** ou Programação Linear Inteira Mista (**MILP**).
3. **Pesos estáticos por turno:** Os fatores de pico são pré-configurados no CSV. *Melhoria:* Integrar APIs de tráfego em tempo real e técnicas de **Aprendizado por Reforço (RL)** para atualizar os pesos das arestas continuamente.

## 🚀 6. Como Executar o Projeto

### Pré-requisitos

- Python 3.9 ou superior instalado.

### Passo a Passo

1. Clone este repositório:
   ```bash
   git clone [https://github.com/LuisMallmannFecaf/rota-inteligente-sabor-express.git](https://github.com/LuisMallmannFecaf/rota-inteligente-sabor-express.git)
   cd rota-inteligente-sabor-express
   ```
