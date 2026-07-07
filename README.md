# AI Agent za analizu GitHub repozitorijuma i procenu rizika

> Predmet: Upravljanje rizikom u razvoju aplikacija elektronskog poslovanja  
> Projekat: Digital Marketplace Platform  
> Model: Ollama (lokalni LLM)

## Opis projekta

AI agent koji pribavlja podatke o razvoju softvera sa GitHub-a (commit-ovi, grane, pull request-ovi) i koristi lokalni LLM model (Ollama) za automatsku analizu i procenu rizika razvoja. Izlaz je strukturisan Markdown izveštaj sa identifikovanim rizicima, pozitivnim indikatorima i konkretnim preporukama.

## Funkcionalni tok

```
Korisnik unosi repo podatke
       ↓
GitHub API pribavlja commit-ove, grane i PR-ove
       ↓
DataProcessor filtrira, agregira i analizira podatke
       ↓
RiskAnalysisAgent šalje strukturisan prompt Ollama LLM-u
       ↓
LLM generiše izveštaj o rizicima
       ↓
Izveštaj se prikazuje u terminalu i čuva kao Markdown fajl
```

## Struktura projekta

```
ai_agent/
├── main.py                  # ulazna tačka aplikacije
├── modules/
│   ├── __init__.py
│   ├── github_client.py     # GitHub API integracija (eksterni podaci)
│   ├── data_processor.py    # obrada i analiza podataka
│   └── agent.py             # AI logika (LangChain + Ollama)
├── data/
│   └── sample_data.json     # primer podataka za testiranje
├── output/                  # generisani izveštaji (kreira se automatski)
├── .env.example             # primer env fajla
├── requirements.txt
└── README.md
```

## Instalacija

### 1. Instalirajte Ollama

```bash
# Linux/macOS
curl -fsSL https://ollama.ai/install.sh | sh

# Windows
# Preuzmite installer sa https://ollama.ai/download
```

### 2. Preuzmite model

```bash
ollama pull llama3.2
```

### 3. Pokrenite Ollama server

```bash
ollama serve
```

### 4. Instalirajte Python zavisnosti

```bash
pip install -r requirements.txt
```

### 5. Podesite environment varijable

```bash
cp .env.example .env
# Otvorite .env i unesite vaš GitHub Personal Access Token
```

## Pokretanje

### Interaktivni mod (preporučeno za prvi put)

```bash
python main.py
```

Agent će vas voditi kroz unos korak po korak.

### Komandna linija — GitHub API

```bash
python main.py --source github \
               --owner elab-development \
               --repo rnaep-oas-projekat-webshopdigitalnihproizvoda_20 \
               --model llama3.2
```

### Komandna linija — lokalni JSON fajl (bez GitHub API-ja)

```bash
python main.py --source file --input data/sample_data.json
```

### Sa filterima

```bash
# Analiziraj samo feature grane
python main.py --source github --branch-filter feature

# Koristi drugi Ollama model
python main.py --source github --model mistral
```

## Svi parametri

| Parametar | Opis | Default |
|-----------|------|---------|
| `--source` | Izvor podataka: `github` ili `file` | `github` |
| `--owner` | GitHub vlasnik repozitorijuma | iz `.env` |
| `--repo` | Naziv repozitorijuma | iz `.env` |
| `--model` | Ollama model | `llama3.2` |
| `--output` | Putanja za izveštaj | `output/risk_report.md` |
| `--input` | JSON fajl (za `--source file`) | `data/sample_data.json` |
| `--branch-filter` | Filter za nazive grana | sve grane |

## Podržani modeli

Agent podržava sve modele dostupne kroz Ollama:

```bash
# Pregled dostupnih modela
ollama list

# Preuzimanje alternativnih modela
ollama pull mistral
ollama pull llama3.1
ollama pull gemma2
```

## Primer izlaza

```markdown
# Izveštaj o rizicima razvoja — elab-development/rnaep-oas-...
**Datum analize:** 28.06.2026 18:00

## 1. Sažetak stanja projekta
Projekat pokazuje dobru aktivnost sa 12 commit-ova...

## 2. Identifikovani rizici

### 2.1 Tehnički rizici
- **[SREDNJI] Fix commit-ovi:** 2 commit-a sadrže "fix"...

## 3. Pozitivni indikatori
- GitFlow konvencija dosledes primenjena...

## 4. Preporuke
1. Povećati pokrivenost testovima...

## 5. Metrike
| Metrika | Vrednost | Ocena |
|---------|----------|-------|
| Ukupno commit-ova | 12 | ✅ |
...
```

## Potrebne biblioteke

- `langchain` — LangChain framework za rad sa LLM modelima
- `langchain-ollama` — LangChain integracija za Ollama
- `langchain-core` — core LangChain komponente
- `requests` — HTTP zahtevi ka GitHub API-ju
- `python-dotenv` — učitavanje environment varijabli iz `.env` fajla

## Poznata ograničenja

- Ollama mora biti pokrenuta lokalno pre pokretanja agenta (`ollama serve`)
- GitHub API ima limit od 60 zahteva/sat bez tokena (5000 sa tokenom)
- Kvalitet izveštaja zavisi od odabranog Ollama modela
- Analiza obuhvata poslednjih 30 commit-ova
