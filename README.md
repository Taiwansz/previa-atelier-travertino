# Previa Conceitual Temporaria — Atelier Travertino & Luz

> **GOVERNANCA DE PUBLICACAO TEMPORARIA (OBRIGATORIO):**
> Este repositorio e uma previa conceitual independente criada exclusivamente para revisao interna.
> **Tornar privado ou apagar este repositorio imediatamente apos aprovacao do Major.**
> Nao e o site oficial de Gih Alves Estetica. Nenhum contato com terceiros deve ser feito a partir desta previa.
> Indexacao bloqueada por `robots.txt` (`Disallow: /`) e `<meta name="robots" content="noindex, nofollow, noarchive, nosnippet">`.

## Proximo Passo de 5 Minutos — Substituir os 11 Placeholders pelos Assets do Google Flow

Esta previa foi publicada inicialmente com **11 placeholders arquitetonicos 9:16** porque o ambiente remoto de build nao possui sessao autenticada do Google nem acesso ao navegador GUI local do Major.

Para aplicar as 11 imagens reais ja geradas no Google Flow em ~5 minutos no computador do Major:

1. No navegador ja logado na conta do Major, abra o projeto do Flow:
   `https://flow.google.com/project/92feb4ee-3f25-4d4d-b33f-a8ad72b5dcac`
2. Baixe as 11 imagens em alta resolucao para uma pasta local (ex.: `originais/`) na ordem de geracao (ou renomeando pelos slugs abaixo):
   - `01` -> `hero-retrato` (mulher elegante, travertino, espaco a esquerda)
   - `02` -> `textura-travertino`
   - `03` -> `clinica-ambiente` (interior creme/dourado)
   - `04` -> `metodo-detalhe` (maos com pote dourado)
   - `05` -> `proc-gerenciamento` (brush facial)
   - `06` -> `proc-laser` (handpiece luz dourada)
   - `07` -> `proc-peelings` (conta-gotas dourado)
   - `08` -> `proc-bioestimuladores` (frasco tampa dourada)
   - `09` -> `proc-toxina` (frasco + seringa tampada em bandeja)
   - `10` -> `proc-skinbooster` (pele orvalhada macro)
   - `11` -> `proc-depilacao` (perna + laser)
3. Na raiz deste repositorio, execute o otimizador WebP responsivo (gera automaticamente `<slug>.webp` 900x1600 e `<slug>-sm.webp` 540x960):
   ```bash
   python3 scripts/optimize_assets.py originais/
   ```
4. Opcionalmente valide localmente (`python3 scripts/audit_preview.py`) e publique a atualizacao:
   ```bash
   git add assets/images/
   git commit -m "chore: substituir placeholders pelos 11 assets 9:16 do Google Flow"
   git push origin main
   ```

## Direcao Visual & Salvaguardas

- **Conceito:** Direcao A — *Atelier Travertino & Luz*.
- **Paleta:** Creme travertino (`#F7F2E8`), marfim (`#FDFBF7`), areia (`#EFE6D8`), espresso (`#261A14`), cacau (`#2B1E17`), marrom leitura (`#4A382E`), ouro escovado (`#9A742B`, somente display >= 24px e graficos), ouro profundo (`#805E1C`, AA normal sobre creme) e champanhe (`#D5B163` / `#C8A252`, AAA sobre espresso).
- **Tipografia:** `Fraunces` (display + italico) + `Plus Jakarta Sans` (interface/leitura) + `JetBrains Mono` (`tabular-nums`), via Google Fonts com `display=swap`.
- **Inspecao de Slots:** adicione `?revisao` a URL (ou clique em **Ver slots (11)** na barra superior) para destacar os 11 slots de imagem e o slot de logo oficial.
- **Restricoes respeitadas:** zero preco, zero depoimento inventado, zero antes/depois, zero promessa de resultado, zero identificacao da modelo como Gih Alves, nota 5,0/867 sempre acompanhada de `(Google, dez/2026)`, zero video e custo zero.
