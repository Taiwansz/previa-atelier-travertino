# Previa Conceitual Temporaria — Atelier Travertino & Luz

> **GOVERNANCA DE PUBLICACAO TEMPORARIA (OBRIGATORIO):**
> Este repositorio e uma previa conceitual independente criada exclusivamente para revisao interna.
> **Tornar privado ou apagar este repositorio imediatamente apos aprovacao do Major.**
> Nao e o site oficial de Gih Alves Estetica. Nenhum contato com terceiros deve ser feito a partir desta previa.
> Indexacao bloqueada por `robots.txt` (`Disallow: /`) e `<meta name="robots" content="noindex, nofollow, noarchive, nosnippet">`.

## Estado dos 11 Assets Visuais (9:16 WebP Responsivo)

Todos os 11 placeholders geometricos foram substituidos por **11 fotografias editoriais conceituais 9:16 fotorrealistas** (otimizadas em `assets/images/<slot>.webp` `900x1600` e `<slot>-sm.webp` `540x960`), respeitando a paleta creme/travertino/dourado fosco, sem texto/logos, sem antes/depois e sem identificar a modelo do Hero como a Gih Alves.

### Troca Opcional pelas Imagens do Projeto Google Flow ou Fotos Reais da Clinica

Como as URLs `flow.google.com/asb/...` exigem sessao autenticada do Google (`HTTP 403` sem cookies no `lh3.googleusercontent.com/rd-asb/`), se o Major quiser substituir estes 11 ativos pelos renders do projeto do Flow (`https://flow.google.com/project/92feb4ee-3f25-4d4d-b33f-a8ad72b5dcac`) ou pelas fotos reais da clinica:

1. Salve os arquivos originais em `originais/` com o slug correspondente (`hero-retrato`, `textura-travertino`, `clinica-ambiente`, `metodo-detalhe`, `proc-gerenciamento`, `proc-laser`, `proc-peelings`, `proc-bioestimuladores`, `proc-toxina`, `proc-skinbooster`, `proc-depilacao`).
2. Execute o otimizador deterministico (gera os 22 WebPs responsivos `900x1600` e `540x960`):
   ```bash
   python3 scripts/optimize_assets.py originais/
   ```
3. Valide e publique:
   ```bash
   python3 scripts/audit_preview.py
   git add assets/images/ docs/screenshots/
   git commit -m "chore: atualizar ativos fotograficos da previa"
   git push origin main
   ```

## Direcao Visual & Salvaguardas

- **Conceito:** Direcao A — *Atelier Travertino & Luz*.
- **Paleta:** Creme travertino (`#F7F2E8`), marfim (`#FDFBF7`), areia (`#EFE6D8`), espresso (`#261A14`), cacau (`#2B1E17`), marrom leitura (`#4A382E`), ouro escovado (`#9A742B`, somente display >= 24px e graficos), ouro profundo (`#805E1C`, AA normal sobre creme) e champanhe (`#D5B163` / `#C8A252`, AAA sobre espresso).
- **Tipografia:** `Fraunces` (display + italico) + `Plus Jakarta Sans` (interface/leitura) + `JetBrains Mono` (`tabular-nums`), via Google Fonts com `display=swap`.
- **Inspeção de slots:** abra `?revisao` para alternar as marcações com **Ocultar slots** e **Ver slots (11)**. A prévia normal mantém apenas o aviso.
- **Restricoes respeitadas:** zero preco, zero depoimento inventado, zero antes/depois, zero promessa de resultado, zero identificacao da modelo como Gih Alves, nota 5,0/867 sempre acompanhada de `(Google, dez/2026)`, zero video e custo zero.

## Checagem responsiva

Com o pacote Playwright e Chromium instalados, sirva esta pasta localmente e rode
`node scripts/check_responsive.cjs http://localhost:8000/` (ajuste a porta se necessário).
O teste inspeciona os links sem abrir o WhatsApp. Verifica a primeira dobra, a área de toque do contato durante a rolagem, o menu, as etapas e o acordeão. Repete cenários com fontes externas bloqueadas e movimento reduzido.
