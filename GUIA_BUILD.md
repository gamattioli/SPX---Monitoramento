# Guia de Build — SPX Monitoramento

Passo a passo para gerar o executável (`.exe`) do SPX Monitoramento a partir
do código-fonte.

## Pré-requisitos

- Python 3.11 ou mais recente instalado na máquina que vai **gerar** o
  executável (não é necessário na máquina que vai **usá-lo**).
- Pasta do projeto completa, com `main.py`, `build.spec` e `build.ps1` juntos.
- Conexão com a internet na primeira vez (o script baixa as dependências via `pip`).

## Passo 1 — Abra o PowerShell na pasta do projeto

Na pasta `app/`, clique com o botão direito segurando **Shift** e escolha
*"Abrir janela do PowerShell aqui"* — ou navegue até lá manualmente:

```powershell
cd "C:\Users\SPXBR8008\Downloads\Projeto Analise\app"
```

## Passo 2 — Rode o script de build

Um único comando cuida de tudo: instala as dependências, limpa builds
antigos e empacota o app com o PyInstaller.

```powershell
.\build.ps1
```

## Passo 3 — Aguarde o processo terminar

Na primeira vez leva alguns minutos — o PyInstaller precisa empacotar o
PySide6, o motor de OCR e suas dependências. O terminal vai mostrar o
progresso; não feche a janela. No final, aparece:

```
Instalando dependencias de build...
Limpando builds anteriores...
Gerando executavel com PyInstaller...
INFO: Building EXE from EXE-00.toc completed successfully.

Pronto! Executavel gerado em: dist\SPX_Monitoramento.exe
```

## Passo 4 — Pegue o executável gerado

O arquivo final fica pronto dentro da pasta `dist`, como um único `.exe` —
sem instalador:

```
app\dist\SPX_Monitoramento.exe
```

Esse arquivo pode ser copiado e usado em qualquer PC Windows, mesmo sem
Python instalado.

## Passo 5 — Teste antes de distribuir

Dê dois cliques no `.exe` e confirme que a janela do SPX Monitoramento abre
normalmente antes de enviar para outras pessoas usarem.

---

## Problemas comuns

**O PowerShell recusa rodar o `build.ps1`** ("não é possível carregar...
desabilitado"): é a política de execução de scripts do Windows. Rode esta
variante uma única vez, só para essa execução:

```powershell
powershell -ExecutionPolicy Bypass -File .\build.ps1
```

**O Windows Defender/antivírus barra o `.exe` na primeira abertura**: é
comum com executáveis gerados por PyInstaller, que não têm assinatura
digital. Clique em *"Mais informações"* → *"Executar assim mesmo"*. Se isso
não for aceitável no ambiente corporativo, é possível assinar o executável
(passo extra, sob demanda).

**O app demora para abrir toda vez**: o build atual é "onefile" — a cada
execução o Windows extrai os arquivos para uma pasta temporária antes de
abrir. Isso é normal e não afeta o uso depois de aberto. Se o atraso
incomodar no dia a dia, dá para trocar para o modo "onedir" (pasta com o
`.exe` e os arquivos já soltos, abre mais rápido).

**O build falha reclamando de módulo não encontrado**: rode manualmente
antes de tentar de novo:

```powershell
pip install -r requirements.txt -r requirements-build.txt
```
