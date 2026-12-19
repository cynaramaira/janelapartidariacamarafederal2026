# Câmara Federal: A Pescaria da Janela Partidária 2026 (PE)

Infográfico interativo desenvolvido por **Cynara Maíra** com auxílio de inteligência artificial para o portal **jamildo.com**.

![Prévia de Câmara Federal: A Pescaria da Janela Partidária 2026 (PE)](./preview.png)

## Para que serve
Mostra as 7 trocas partidárias registradas na bancada pernambucana da Câmara dos Deputados durante a janela de 2026, destacando quem ganhou cadeiras (PSD +2) e quem perdeu (União Brasil -2).

## O que o leitor encontra e consegue fazer
Exibe o painel de partidos da bancada de Pernambuco com fotos dos deputados federais e o botão interativo `Exibir Pós-Janela` para comparar o desenho antes e depois das filiações.

## Acesso online
- **Visualização interativa (GitHub Pages):** https://cynaramaira.github.io/janelapartidariacamarafederal2026/

## Onde foi usado no jamildo.com
- [Sete deputados federais mudam de partido na janela partidária de olho na disputa João x Raquel](https://jamildo.com/politica/sete-deputados-federais-mudam-de-partido-na-janela-partidaria-de-olho-na-disputa-joao-x-raquel.html) (2026-04-06)

## Como funciona por baixo dos panos
Combina o painel visual em `index.html` (Tailwind CSS) com o script `deputados.py` (BeautifulSoup + Requests), usado para extrair as fotos oficiais da 57ª legislatura no portal da Câmara e salvá-las em `fotos_camara_pe/` junto ao CSV de URLs.

- **Tecnologias detectadas:** Tailwind CSS.
- **Arquivos principais:** `deputados.py`, `fotos_camara_pe/andré-ferreira.jpg`, `fotos_camara_pe/augusto-coutinho.jpg`, `fotos_camara_pe/carlos-veras.jpg`, `fotos_camara_pe/clarissa-tércio.jpg`, `fotos_camara_pe/clodoaldo-magalhães.jpg` (e mais 24 arquivos).

## Fonte dos dados
- Câmara dos Deputados (bancada de Pernambuco) e apuração do jamildo.com.

---

> **Nota de transparência e automação:** O código deste repositório foi desenvolvido com auxílio de inteligência artificial como apoio à produção jornalística. Este `README.md` (incluindo a captura da prévia visual e o cruzamento com as matérias publicadas) foi gerado e padronizado de forma automatizada com o **Antigravity** a partir da leitura dos arquivos reais do repositório.
