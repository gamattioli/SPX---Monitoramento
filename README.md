# SPX Monitoramento

Aplicativo desktop (Windows) que lê imagens dos dashboards operacionais "LM Hub"
(prints como o exportado do painel SPX), extrai os dados via OCR e compila tudo
em uma planilha `.xlsx` estruturada — uma linha por arquivo processado.

## Funcionalidades

- Seleção de uma pasta com várias imagens (`.png`, `.jpg`, `.jpeg`, `.bmp`, `.tif`, `.tiff`).
- Leitura por OCR (RapidOCR, sem depender de instalar o Tesseract separadamente).
- Tabela de conferência com status por linha (`✔` campos-chave OK / `⚠` algo não foi lido).
- Aba **Dashboard** com cards de resumo e gráficos agregados por hub.
- Exportação da base compilada para `.xlsx`.

## Colunas extraídas

| Coluna | Origem no dashboard |
| --- | --- |
| Hub | Nome do hub (título, sem ciclo/sorting code/sufixo `SPX`) |
| Ciclo | Ex.: `AM`, `PM1` — extraído do título |
| Sorting Code | Ex.: `LSC-21` — extraído do título (prefixo `HUB-` é descartado) |
| Total Disponível / Roteirizado / LH / Backlog | Cards do topo |
| SPR Geral / Total Rotas | Cards do topo |
| Produção (Data) / Expedição (Data) | Bloco "Produção" |
| Hora Inicial / Hora Final / Duração | Bloco "Tempo de roteirização" |
| Data Roteirização | Bloco "Data roteirização" |
| Intercept / Erro Ordem / Baixo ADO | Bloco "Pedidos não roteirizados" |
| Cenário Atual do Pool | Bloco "Cenário atual do pool" |
| Passeio - Rotas / Volume / SPR | Gráficos "Rotas Vs SPR por modal" e "Volume por modal" (modal Passeio) |
| Moto - Rotas / Volume / SPR | Mesmos gráficos, modal Moto |

Os modais Fiorino/Van, o detalhamento por letra e a quebra por região não são
extraídos (fora do escopo definido para este projeto).

## Rodando em modo desenvolvimento

Requer Python 3.11+.

```powershell
pip install -r requirements.txt
python main.py
```

## Gerando o executável (.exe)

```powershell
.\build.ps1
```

O executável final fica em `dist\SPX_Monitoramento.exe` — é um único
arquivo, não precisa de Python instalado na máquina de destino. Se preferir
rodar o PyInstaller manualmente:

```powershell
pip install -r requirements.txt -r requirements-build.txt
pyinstaller build.spec --noconfirm
```

> O `build.spec` já cuida de empacotar os arquivos de modelo (`.onnx`) e
> configuração do RapidOCR, que ficam dentro do pacote pip e **não** são
> incluídos automaticamente pelo PyInstaller — sem isso o `.exe` abriria mas
> falharia ao tentar ler a primeira imagem.

Build em modo "onefile": o primeiro início de cada execução é mais lento
(o Windows extrai os arquivos para uma pasta temporária). Se isso incomodar
no uso diário, dá pra trocar para modo "onedir" (pasta com o `.exe` + DLLs
soltos, inicia mais rápido) removendo o bloco `EXE(...)` do `build.spec` e
usando `EXE` + `COLLECT` — me avisa se quiser essa variante.

## Estrutura do projeto

```
app/
├── main.py                 # Janela principal (PySide6) e fluxo da UI
├── ocr_extractor.py        # OCR (RapidOCR) + parsing dos campos do dashboard
├── dashboard_widgets.py    # Aba Dashboard: cards de resumo e gráficos (matplotlib)
├── style.py                # Paleta de cores e stylesheet (QSS) da aplicação
├── requirements.txt        # Dependências para rodar em modo desenvolvimento
├── requirements-build.txt  # Dependência extra para gerar o executável
├── build.spec              # Spec do PyInstaller
└── build.ps1               # Script de conveniência para o build
```

## Limitações conhecidas

- A extração depende da qualidade do print (resolução, foco, compressão).
  Prints muito pequenos ou com baixa qualidade tendem a reduzir a precisão do OCR.
- O parsing dos valores dentro dos gráficos de barra (Passeio/Moto) usa a
  posição das caixas de texto detectadas pelo OCR, não um rótulo direto —
  é a parte mais sensível a variações de layout entre imagens.
- Linhas marcadas com `⚠` na coluna Status indicam que pelo menos um campo-chave
  (Hub, Sorting Code, Total Rotas ou Total Disponível) não foi lido — vale
  conferir manualmente essas linhas antes de consolidar a base.
