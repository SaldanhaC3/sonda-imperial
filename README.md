<div align="center">

<img src="assets/sonda.png" width="88" alt="Sonda Imperial">

# Sonda Imperial

**Inteligência de anúncios da Biblioteca de Anúncios do Facebook/Meta — sem login, sem API paga, sem limites.**

Extraia todos os anúncios de um nicho ou concorrente, descubra quais criativos estão *realmente* performando (não só rodando) e monte insights de copy e formato em minutos.

[Como funciona](#como-funciona) ·
[Instalação](#instalação) ·
[Aplicação desktop](#aplicação-desktop--sonda-imperial) ·
[Índice de Força](#-índice-de-força-pontuação-dos-anúncios) ·
[Linha de comando](#uso-pela-linha-de-comando) ·
[Contribuindo](#contribuindo)

</div>

---

## O que é

A [Biblioteca de Anúncios do Facebook](https://www.facebook.com/ads/library/) é pública e mostra todo anúncio ativo (ou já veiculado) na Meta — mas navegar manualmente, anúncio por anúncio, para analisar a concorrência é lento e não escala.

A **Sonda Imperial** automatiza essa coleta: aponta para um termo de busca ou URL, e ela devolve todos os anúncios correspondentes com criativos, textos, CTAs, formatos, plataformas e uma **pontuação de força** que aponta quais criativos são vencedores comprovados — tudo isso em uma aplicação desktop com tema Star Wars, ou por linha de comando para quem prefere automatizar.

Não usa nenhuma API paga do Facebook nem precisa de login: abre a página pública em um navegador automatizado (Chromium via [Playwright](https://playwright.dev/)) e intercepta as respostas internas que a própria página já carrega ao rolar a lista de resultados.

<p align="center">
  <img src="docs/screenshot-resultados.png" width="820" alt="Sonda Imperial — tela de resultados com painéis de inteligência">
</p>

## Por que existe

Ferramentas equivalentes (ex.: actors pagos do Apify) cobram por execução ou por resultado. Este projeto entrega o mesmo dado — extração completa de criativos, textos e metadados da Ad Library — como código aberto, rodando localmente, sem custo por uso e sem limite de volume.

## Como funciona

1. Você informa um termo de busca (ex.: `"nanoblading"`), país e quantidade desejada — ou cola uma URL da Ad Library com filtros avançados.
2. A ferramenta monta a URL de busca e abre a Biblioteca de Anúncios num Chromium headless.
3. Conforme a página rola automaticamente, a Ad Library carrega mais resultados via chamadas GraphQL internas — a ferramenta intercepta essas respostas de rede diretamente (sem depender de `doc_id`/tokens internos do Facebook, que mudam com frequência — por isso é resistente a atualizações do site).
4. Cada anúncio é normalizado para um schema plano e consistente, pontuado pelo [Índice de Força](#-índice-de-força-pontuação-dos-anúncios), e exportado em **JSON** e **CSV**.

## Instalação

Requer **Python 3.9+** (testado com 3.12) e Windows, macOS ou Linux.

```bash
git clone https://github.com/SaldanhaC3/sonda-imperial.git
cd sonda-imperial
pip install -r requirements.txt
playwright install chromium
```

Isso instala as dependências (`playwright`, `rich`, `flask`, `pywebview`) e baixa o Chromium que o Playwright usa internamente (cerca de 1 GB em disco, download único).

### 🤖 Peça para a sua IA instalar isso

Se você usa um assistente de IA com acesso ao terminal (Claude Code, Cursor, Copilot Workspace, etc.), cole o prompt abaixo — ele clona, instala e configura tudo sozinho, incluindo o atalho na área de trabalho.

```
Instale a aplicação "Sonda Imperial" no meu computador a partir de
https://github.com/SaldanhaC3/sonda-imperial

Siga estes passos:
1. Clone o repositório para uma pasta apropriada (pergunte onde, se não for óbvio).
2. Rode `pip install -r requirements.txt` e depois `playwright install chromium`
   dentro da pasta clonada.
3. No Windows, crie um atalho na área de trabalho chamado "Sonda Imperial" que
   execute `pythonw SondaImperial.pyw` a partir da pasta do projeto, usando o
   ícone `assets/sonda.ico`. Em macOS/Linux, explique como rodar
   `python SondaImperial.pyw` (ou crie um lançador equivalente do SO).
4. Abra a aplicação (ou rode `python SondaImperial.pyw` / `python -m fb_ads_scraper --help`)
   para confirmar que instalou corretamente, e me mostre o resultado.

Não é necessária nenhuma chave de API ou login — a ferramenta usa a Biblioteca
de Anúncios pública do Facebook. Se `playwright install chromium` falhar,
verifique se há Python 3.9+ instalado e tente novamente.
```

## A ferramenta é sua

A Sonda roda inteira no seu computador e não depende do autor para funcionar.

- **Coleta.** Não pede login, chave de API nem cadastro. O navegador automatizado abre sem sessão e acessa só a Biblioteca pública do Facebook.
- **Arquivos.** As coletas ficam na pasta `output/` da sua cópia, que o Git ignora. A Sonda não envia nada ao autor e não tem telemetria.
- **MCP da Meta (opcional).** Você entra com a sua própria conta do Facebook, na tela da Meta. O login fica entre o seu programa de IA e a Meta. A Sonda não recebe a senha nem o token.
- **IA (opcional).** Se você usar a skill, a sua IA lê o resumo da coleta, e o conteúdo segue as regras do serviço que você escolheu.

Os prints deste README usam anunciantes fictícios.

## Skill para IAs que usam o MCP de anúncios da Meta

O repositório inteiro é uma skill. O [MCP da Meta](https://mcp.facebook.com/ads) dá à IA os números da sua conta. A Sonda acrescenta o que os concorrentes mantêm no ar. O [`SKILL.md`](SKILL.md) ensina a IA a ler a conta, coletar a concorrência, montar hipóteses de teste e criar tudo pausado, com a sua aprovação antes de gastar.

Para instalar no Claude Code:

```bash
git clone https://github.com/SaldanhaC3/sonda-imperial.git "$HOME/.claude/skills/sonda-imperial"
cd "$HOME/.claude/skills/sonda-imperial"
pip install -r requirements.txt
playwright install chromium
```

Depois peça, por exemplo: "use a sonda-imperial para planejar um teste de anúncios de nanoblading". Em outras IAs com terminal, mande ler o `SKILL.md`. Em chat sem acesso ao seu computador ela não funciona, porque a coleta roda na sua máquina.

A opção `--brief` gera um `_resumo.md` para a IA ler no lugar do JSON. Em uma coleta real de 50 anúncios, o resumo ficou com 9 KB e o JSON com 257 KB. Ele traz os 15 criativos mais fortes, junta as cópias do mesmo texto e deixa fora da lista os anúncios de catálogo sem texto próprio.

O `SKILL.md` conecta a IA à Meta pedindo só leitura (`ads_read`). Liberar a criação de anúncios é uma decisão sua, em outro login.

**O que já foi testado.** Em dezembro de 2026, a skill rodou do login ao plano de teste com uma conta de anúncios real, só leitura. A conta não tinha campanhas. Por isso, a análise de resultados com histórico e a criação de campanha ainda não foram testadas na prática. A coleta de concorrentes, que não usa login, foi testada do zero no Windows. Em macOS e Linux, falta o teste em máquina real. O servidor da Meta está em beta e as ferramentas variam por conta. Achou diferença? Abra uma issue.

## Aplicação desktop — Sonda Imperial

<p align="center">
  <img src="docs/screenshot-inicio.png" width="820" alt="Sonda Imperial — tela inicial">
</p>

A forma mais fácil de usar é a interface gráfica:

```bash
python SondaImperial.pyw
# ou, sem abrir console (Windows):
pythonw SondaImperial.pyw
```

Isso sobe um servidor local (Flask, porta `8674`) e abre uma janela nativa (via [pywebview](https://pywebview.flowrl.com/)) com:

- **Formulário de varredura** — termo, país, quantidade (50/100/300/ilimitado) e status dos anúncios, com barra de progresso e botão de cancelar
- **Painéis de inteligência automáticos** — vencedores por Índice de Força, principais anunciantes, CTAs mais usados, formatos e destinos dos links (WhatsApp, Instagram, site próprio)
- **Detecção de variações de criativo** — quando o mesmo anunciante replica um criativo em vários anúncios, eles ganham um selo 🧬 clicável que filtra o grupo (veja [abaixo](#-detecção-de-variações-de-criativo))
- **Galeria de criativos** ordenada por força, com miniatura, badge de vídeo, CTA e link direto para o anúncio na Biblioteca
- **Histórico clicável** de varreduras anteriores e botões para abrir o JSON/CSV exportados

### Criando um atalho na área de trabalho (Windows)

```powershell
$py = Split-Path (Get-Command python).Source
$pythonw = Join-Path $py "pythonw.exe"
$proj = (Get-Location).Path
$ws = New-Object -ComObject WScript.Shell
$sc = $ws.CreateShortcut("$env:USERPROFILE\Desktop\Sonda Imperial.lnk")
$sc.TargetPath = $pythonw
$sc.Arguments = '"' + (Join-Path $proj "SondaImperial.pyw") + '"'
$sc.WorkingDirectory = $proj
$sc.IconLocation = (Join-Path $proj "assets\sonda.ico") + ",0"
$sc.Save()
```

## ⚡ Índice de Força (pontuação dos anúncios)

Nem todo anúncio ativo é um anúncio bom — mas um anúncio que **fica meses no ar, é replicado em várias variações e roda em várias plataformas** quase certamente está performando (senão o anunciante o teria pausado). O Índice de Força (0–100) formaliza essa lógica para você priorizar onde estudar:

| Sinal | Peso | Satura em |
|---|---|---|
| Tempo no ar (`days_running`) | 60 pts | 180 dias |
| Variações do criativo (`collation_count`) | 25 pts | 10 variações |
| Amplitude de plataformas | 15 pts | 4 plataformas |

Anúncios já inativos recebem penalidade de 30% no score (tiveram vida, mas não sobreviveram). Classificação (`force_tier`):

| Tier | Score | Leitura |
|---|---|---|
| 🏆 **lendário** | 70+ | Veterano escalado — estude e modele |
| 💪 **forte** | 45–69 | Sobrevivente comprovado |
| 🔵 **regular** | 20–44 | Ainda se provando |
| ⚪ **em teste** | <20 | Recém-lançado — observe, não copie ainda |

Os campos `force_score`, `force_tier` e `days_running` saem em todo anúncio do JSON e nas primeiras colunas do CSV. Na aplicação desktop, a galeria é ordenada por essa pontuação e há um painel dedicado aos "Vencedores".

## 🧬 Detecção de variações de criativo

Quando o mesmo anunciante (mesma página) publica o mesmo texto de anúncio em várias entradas separadas da Biblioteca — comum em testes A/B de imagem/vídeo com a mesma copy — a Sonda Imperial agrupa essas variações automaticamente e rotula os grupos (A, B, C...) por tamanho. Um selo colorido aparece em cada card do grupo; clicar nele filtra a galeria para mostrar só aquele conjunto. Criativos com Índice de Força alto **e** selo de variação são o sinal mais forte da amostra: validados pelo tempo *e* escalados deliberadamente.

## 🆕 O que mudou desde a última coleta

Ao abrir uma coleta, o app procura em `output/` a coleta anterior do mesmo termo e mostra quantos anúncios são novos e quantos saíram. Os novos ganham o selo 🆕 no card. Se a coleta atual for menor que a anterior (limite de quantidade mais baixo), o número de "saíram" não aparece, porque não dá para saber se o anúncio saiu do ar ou só ficou fora da amostra.

## 📄 Relatório para cliente

Com uma coleta aberta, o botão **Relatório** gera `output/<coleta>_relatorio.html` e abre no navegador: totais, os 12 anúncios mais fortes com link para a Biblioteca, quem mais anuncia, CTAs, formatos, destinos e o que mudou desde a coleta anterior. Para virar PDF, use Ctrl+P → Salvar como PDF. Pela linha de comando, adicione `--report`.

## ⏰ Coleta agendada

A comparação entre coletas fica mais útil com coletas regulares. No Windows, o Agendador de Tarefas resolve. Exemplo para toda segunda às 8h (rode na pasta do projeto, ajustando o termo):

```powershell
$acao = New-ScheduledTaskAction -Execute python -Argument '-m fb_ads_scraper --keyword nanoblading --max-results 100 --report' -WorkingDirectory $PWD
Register-ScheduledTask "Sonda nanoblading" -Action $acao -Trigger (New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At 8am)
```

Mantenha o mesmo `--max-results` entre coletas para que a contagem de anúncios que saíram do ar continue válida. Para remover: `Unregister-ScheduledTask "Sonda nanoblading"`.

## Uso pela linha de comando

### Modo simples (palavra-chave)

Não precisa de URL — informe só o termo de busca:

```bash
python -m fb_ads_scraper --keyword "nanoblading" --country BR --max-results 100
```

### Modo URL (filtros avançados)

1. Acesse a [Biblioteca de Anúncios](https://www.facebook.com/ads/library/), monte sua busca (palavra-chave, país, status, tipo de mídia...).
2. Copie a URL completa da barra de endereços.
3. Execute:

```bash
python -m fb_ads_scraper "https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=BR&q=fitness&search_type=keyword_unordered" --max-results 100
```

Os arquivos são gravados em `output/fb_ads_<busca>_<data-hora>.json` e `.csv`.

### Opções

| Opção | Descrição | Padrão |
|---|---|---|
| `--keyword TERMO` | Busca por palavra-chave (dispensa a URL) | — |
| `--country XX` | País no modo keyword (`ALL` = todos) | `BR` |
| `--status active\|inactive\|all` | Status no modo keyword | `active` |
| `--max-results N` | Limite de anúncios (0 = ilimitado) | `0` |
| `--format json\|csv\|both` | Formato de saída | `both` |
| `--output DIR` | Pasta de saída | `output/` |
| `--headful` | Abre o navegador visível (depuração) | oculto |
| `--timeout SEG` | Tempo máximo de coleta em segundos | `600` |

Também funciona com URLs de anúncios de uma página específica (`view_all_page_id=...`) e de anúncio único (`id=...`).

### Exemplos

```bash
# Anúncios ativos de "curso online" no Brasil, sem limite
python -m fb_ads_scraper "https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=BR&q=curso%20online&search_type=keyword_unordered"

# Todos os anúncios de uma página específica, só JSON
python -m fb_ads_scraper "https://www.facebook.com/ads/library/?active_status=all&ad_type=all&country=ALL&view_all_page_id=123456789" --format json

# 50 resultados, navegador visível (útil para depurar)
python -m fb_ads_scraper "<URL>" --max-results 50 --headful
```

## Campos de saída (JSON)

- **Anúncio:** `ad_archive_id`, `ad_title`, `ad_body`, `ad_caption`, `cta_text`, `cta_type`, `link_url`, `link_description`, `display_format`
- **Pontuação:** `force_score`, `force_tier`, `days_running` (veja [Índice de Força](#-índice-de-força-pontuação-dos-anúncios))
- **Mídia:** `images[]` (`original_url`, `resized_url`), `videos[]` (`video_hd_url`, `video_sd_url`, `video_preview_image_url`), `cards[]` (carrossel: título/texto/CTA por card)
- **Página:** `page_name`, `page_id`, `page_like_count`, `page_categories`, `page_profile_uri`, `page_profile_picture_url`
- **Métricas:** `impressions`, `spend`, `reach_estimate`, `currency`, `total_active_time`
- **Campanha:** `start_date`, `end_date`, `is_active`, `publisher_platform[]`, `targeted_or_reached_countries`, `collation_count`

No CSV, listas são achatadas em colunas de texto (`image_original_urls`, `video_urls` etc., separadas por ` | `). O arquivo usa codificação `utf-8-sig` e abre corretamente no Excel.

## Arquitetura do projeto

```
sonda-imperial/
├── fb_ads_scraper/          # núcleo do scraper (usável via CLI ou importado)
│   ├── cli.py                → argparse: modo --keyword ou URL completa
│   ├── scraper.py            → Playwright: auto-scroll + interceptação de /api/graphql/
│   ├── parser.py             → normalização do JSON bruto para o schema plano
│   ├── scoring.py            → cálculo do Índice de Força
│   └── exporter.py           → exportação JSON/CSV
├── app/                      # aplicação desktop (Flask + pywebview)
│   ├── server.py              → API local, agregações, agrupamento de variações
│   ├── templates/index.html
│   └── static/{style.css,app.js}
├── SondaImperial.pyw         # inicializador da janela desktop
├── assets/                   # ícone da aplicação
└── output/                   # resultados exportados (não versionado)
```

Anúncios são identificados na resposta bruta do Facebook por conter as chaves `ad_archive_id` e `snapshot`, em qualquer profundidade da árvore JSON — uma varredura recursiva (`extract_ads_from_payload` em `parser.py`) em vez de um caminho fixo, o que torna a extração resistente a mudanças de estrutura da API interna do Facebook.

## Testes

```bash
python -m unittest
```

## Limitações conhecidas

- **Impressões, gastos e alcance** só são divulgados pelo Facebook para anúncios de temas sociais, eleições ou política (transparência obrigatória). Anúncios comerciais comuns têm esses campos vazios — isso é uma limitação da própria Biblioteca, não do scraper.
- Volume muito alto em sequência pode gerar bloqueio temporário (rate limit) do Facebook. Se acontecer, aguarde alguns minutos ou use `--headful`.
- O Facebook muda o site com frequência; se a coleta parar de funcionar, o ponto mais provável de ajuste é o filtro de respostas em `fb_ads_scraper/scraper.py` (`_on_response`).
- Uso previsto para pesquisa de mercado e inteligência competitiva sobre dados já públicos. Respeite os [Termos de Serviço](https://www.facebook.com/terms) da Meta e a legislação de proteção de dados aplicável ao seu uso.

## Contribuindo

Contribuições são bem-vindas — abra uma *issue* para bugs/ideias ou um *pull request* diretamente. Sugestões de próximos passos:

- Monitoramento recorrente com histórico de sobrevivência de criativos
- Download local dos criativos (as URLs do CDN do Facebook expiram em semanas)
- Transcrição automática de vídeos vencedores
- Comparação lado a lado entre nichos/concorrentes

## Licença

[MIT](LICENSE) — use, modifique e distribua livremente.
