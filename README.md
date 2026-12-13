# Lost Ruins: Hords of Doom

Jogo 2D de ação e exploração de masmorras, desenvolvido em Python com Pygame para a disciplina de Introdução à Programação do Centro de Informática (CIn) da Universidade Federal de Pernambuco (UFPE).

Explore ambientes interligados, atravesse abismos, resolva desafios, encontre armas e chaves, derrote dois chefes e chegue ao altar no topo da torre.

## Funcionalidades

- **Exploração:** atravesse plataformas móveis, ative interruptores para liberar o arco e acerte os olhos que formam uma ponte sobre o Abismo dos Olhos.
- **Combate:** use espada e arco contra esqueletos, o lagarto do covil e o chefão da Sala do Chefe. Acerte os olhos do chefão com flechas e desvie dos blocos móveis durante a luta.
- **Progressão:** abra baús, reúna chaves de prata e ouro e use um inventário de cinco espaços. Derrotar o lagarto libera a chave dourada; vencer o chefão abre a passagem para a torre e seu altar.
- **Áudio:** trilha orquestral em loop durante a partida, carregada de `assets/musicas/tema_principal.ogg`.
- **Interface:** tutorial, dicas de interação, indicador de vida, inventário e telas de vitória e derrota.

## Requisitos

- Python 3.12 ou 3.13 (recomendado; veja alternativas no [guia de execução](docs/COMO_RODAR.md)).
- Dependências listadas em `requirements.txt`.

## Instalação e execução

Na pasta do repositório, crie e ative um ambiente virtual e instale as dependências:

```bash
python -m venv .venv
```

No Windows PowerShell, ative-o com:

```powershell
.\.venv\Scripts\Activate.ps1
```

No Linux ou macOS, use:

```bash
source .venv/bin/activate
```

Instale as dependências e inicie o jogo:

```bash
python -m pip install -r requirements.txt
python main.py
```

O [guia de execução](docs/COMO_RODAR.md) traz instruções detalhadas, incluindo alternativas para versões diferentes do Python.

## Controles

| Tecla ou ação | Função |
| --- | --- |
| `W`, `A`, `S`, `D` ou setas | Movimentar o personagem |
| `Espaço` | Atacar com a espada ou disparar flechas, conforme o item selecionado |
| `F` | Interagir com baús, portões e altar |
| `E` | Abrir ou fechar o inventário |
| `1` a `5` ou roda do mouse | Selecionar um espaço do inventário |
| `H` | Abrir ou fechar o tutorial na entrada da masmorra |
| `Enter` ou `Esc` | Confirmar opções ou fechar telas e menus |

## Estrutura do projeto

```text
jogo_ip/
├── assets/       # Imagens, fontes, sprites e músicas
├── docs/         # Guias de execução e colaboração
├── jogo/         # Lógica, mapas, personagens, combate e áudio
├── tests/        # Testes automatizados
├── main.py       # Ponto de entrada do jogo
└── requirements.txt
```

Para executar os testes automatizados:

```bash
python -m unittest discover -s tests
```

## Desenvolvedores

As fotos podem ser adicionadas por link ou como arquivos em `assets/desenvolvedores/`, usando o nome de usuário como nome do arquivo (por exemplo, `fms5.jpg`). Para arquivos locais, substitua “Adicionar foto” pelo Markdown da imagem.

| Foto | Desenvolvedor | Usuário |
| --- | --- | --- |
| <img src="assets/desenvolvedores/fms5.jpeg" width="64" alt="Foto de Felipe Manoel Silva">| Felipe Manoel Silva | `fms5` |
| Adicionar foto | Karllos Henrique Almeida Braga de Souza | `khabs` |
| <img src="assets/desenvolvedores/mjhs.jpeg" width="64" alt="Foto de Mateus Juan Higino dos Santos"> | Mateus Juan Higino dos Santos | `mjhs` |
| Adicionar foto | Matheus Santos de Mesquita | `msm5` |
| Adicionar foto | Rodrigo Soares Negreiros | `rsn` |
| Adicionar foto | Thalisson Lucas Ramos Matias | `tlrm` |

Exemplo de célula com foto local: `![Felipe Manoel Silva](assets/desenvolvedores/fms5.jpg)`.

## Documentação

- [Como configurar e rodar o jogo](docs/COMO_RODAR.md)
- [Guia de Git da equipe](docs/GUIA_GIT.md)
- [Créditos e licença da fonte Cinzel](assets/fontes/CREDITOS_CINZEL.md)
