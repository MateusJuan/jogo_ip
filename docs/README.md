# Lost Ruins: Hords of Doom

Jogo 2D de ação e exploração de masmorras desenvolvido em Python com a biblioteca Pygame para a disciplina de Introdução à Programação do Centro de Informática (CIn) da Universidade Federal de Pernambuco (UFPE).

## Visão Geral

Em **Lost Ruins: Hords of Doom**, o jogador explora uma masmorra dividida em múltiplos ambientes interconectados. Para avançar até o altar no topo da torre, é necessário superar plataformas móveis sobre abismos, enfrentar inimigos, coletar armas e chaves específicas para destrancar portões e derrotar o guardião do covil.

## Funcionalidades Principais

* **Exploração em Múltiplos Ambientes**:
  * **Entrada da Masmorra (`lobby`)**: sala inicial com abismo central atravessado por três plataformas móveis horizontais, baú de equipamentos iniciais e portão norte com animação de abertura por proximidade.
  * **Salão Central (`salao`)**: hub de conexão com patrulha de esqueletos e acessos trancados para as alas adjacentes.
  * **Labirinto (`labirinto`)**: corredor com paredes internas e campo de visão radial reduzido ao redor do personagem até a abertura do baú central.
  * **Covil do Lagarto (`ala_leste`)**: arena de combate contra o chefe final da masmorra.
  * **Torre (`torre`)**: câmara superior com pilares e altar de ativação para conclusão do jogo.
* **Sistema de Combate**:
  * **Espada**: ataque corpo a corpo direcional com área de acerto ajustada à orientação do personagem e tempo de recarga.
  * **Arco e Flecha**: disparo de projéteis à distância com cálculo vetorial e detecção de colisão por subpassos.
* **Batalha contra Chefe (`lagarto.py`)**: máquina de estados cíclica composta por fase de preparação (com linha visual indicando a trajetória do disparo), rajada de projéteis de fogo e janela de vulnerabilidade (cooldown) na qual apenas ataques de espada causam dano.
* **Inventário e Progressão**: capacidade para 5 itens selecionáveis por teclas numéricas (`1` a `5`) ou roda do mouse, painel de inventário expandido (`E`), abertura de baús e destrancamento de portões de prata e ouro.
* **Sistema de Áudio (`audio.py`)**: reprodução em loop de uma única composição orquestral de aproximadamente 1 minuto e 45 segundos, contínua em todos os mapas e na tela de vitória. A faixa foi editada no Maestro e usa corne inglês, harpa, violoncelo, trompa e tímpanos.
* **Interface e Usabilidade**: indicador de vida em corações (com suporte a dano fracionado de meio coração), contador de inimigos restantes, dicas contextuais de interação (`F`), painel de tutorial na entrada (`H`) e telas de derrota e créditos finais.

## Estrutura de Pastas

```text
lost-ruins/
├── main.py                  # Ponto de entrada: instancia Aplicacao e inicia o loop principal
├── assets/                  # Recursos multimídia do projeto
│   ├── fontes/              # Tipografia utilizada na interface (Cinzel.ttf)
│   ├── movimento_jogador/   # Sprite sheets de respiração, caminhada e ataque do personagem
│   └── musicas/             # Tema principal em OGG e exportação fonte do Maestro em MP3
├── jogo/                    # Pacote principal com toda a lógica e renderização
│   ├── aplicacao.py         # Gerenciamento da janela, câmera com zoom, loop (dt), eventos e HUD
│   ├── configuracoes.py     # Constantes globais (grade 17x17, células 40px, FPS, velocidade, zoom)
│   ├── blocos.py            # Identificadores numéricos dos terrenos, listas de colisão e texturas
│   ├── mundos.py            # Classe Mundo e construção das matrizes e entidades de cada sala
│   ├── mapa.py              # Validação de movimento, portas, baús, espinhos e renderização do mapa
│   ├── jogador.py           # Classe Jogador: movimentação, pilha de teclas, vida, inventário e ataques
│   ├── inimigos.py          # Classe inimigos: patrulha autônoma na grade, dano e animações
│   ├── lagarto.py           # Lógica de estados, mira, disparos e renderização do chefe
│   ├── arco.py              # Classe Projetil (flechas e fogo) com integração por subpassos
│   ├── plataformas.py       # Classe Plataforma: balsas móveis e sincronização com o jogador
│   ├── recursos.py          # Carregamento, recorte de sprite sheets e cache de imagens
│   ├── entrada.py           # Geração procedural dos elementos gráficos da Entrada da Masmorra
│   ├── arte_covil.py        # Geração procedural do piso octogonal e braseiros do covil
│   ├── arte_portao.py       # Geração procedural dos portões metálicos e ícones de chaves
│   ├── arte_inimigo.py      # Construção matricial dos sprites dos esqueletos
│   ├── arte_lagarto.py      # Recorte e alinhamento das poses do chefe a partir da sprite sheet
│   ├── audio.py             # Classe TrilhaSonora: tema único em loop para todo o jogo
│   └── textos.py            # Carregamento da fonte e renderização escalada
└── tests/                   # Suíte de testes automatizados com unittest
    ├── test_audio.py        # Testes unitários e de integração do sistema de áudio e troca de salas
    └── test_sala5.py        # Testes do ciclo do chefe, combate, projéteis, chaves e reinício
```

## Requisitos e Execução

### Pré-requisitos

* Python 3.10 ou superior
* Biblioteca Pygame (`pygame`)

### Instalação

```bash
git clone <URL_DO_REPOSITORIO>
cd <PASTA_DO_PROJETO>
pip install pygame
```

### Executar o Jogo

```bash
python main.py
```

### Trilha Sonora

A faixa que o jogo reproduz é `assets/musicas/tema_principal.ogg`. O MP3 exportado do projeto no Maestro foi mantido em `assets/musicas/` como fonte da versão do jogo.

### Executar os Testes Automatizados

```bash
python -m unittest discover -s tests
```

## Controles

| Tecla / Ação | Função |
| :--- | :--- |
| `W`, `A`, `S`, `D` ou Setas | Movimentar o personagem |
| `Espaço` | Atacar com o item selecionado (Espada ou Arco) |
| `F` | Interagir com baús, portas trancadas e altar |
| `E` | Abrir ou fechar o inventário expandido |
| `1` a `5` ou Roda do Mouse | Selecionar slot do inventário |
| `H` | Abrir ou fechar o tutorial (na Entrada da Masmorra) |
| `Enter` / `Esc` | Confirmar opções ou fechar menus |

## Equipe

* Felipe Manoel Silva (`fms5`)
* Karllos Henrique Almeida Braga de Souza (`khabs`)
* Mateus Juan Higino dos Santos (`mjhs`)
* Matheus Santos de Mesquita (`msm5`)
* Rodrigo Soares Negreiros (`rsn`)
* Thalisson Lucas Ramos Matias (`tlrm`)
