# Modul za AI logiku — LangChain agent sa Ollama LLM modelom. Analizira GitHub podatke i generiše strukturisan izveštaj o rizicima.

from datetime import datetime
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser


class RiskAnalysisAgent:
    
    # AI agent koji analizira GitHub podatke i procenjuje rizike razvoja. Koristi LangChain sa Ollama lokalnim LLM modelom.
    

    def __init__(self, model: str = "llama3.2"):
        self.model_name = model
        self.llm = self._init_llm()
        self.chain = self._build_chain()

    def _init_llm(self) -> OllamaLLM:
        # Inicijalizuje Ollama LLM model.
        return OllamaLLM(
            model=self.model_name,
            temperature=0.3, 
            timeout=120
        )

    def _build_chain(self):
        # Gradi LangChain lanac: prompt → LLM → parser.
        prompt = PromptTemplate(
            input_variables=[
                "repo_name",
                "repo_description",
                "total_commits",
                "total_branches",
                "feature_branches",
                "active_days",
                "risk_count",
                "risk_ratio",
                "risk_commits",
                "authors",
                "recent_commits",
                "open_prs",
                "jira_keys",
                "gitflow_compliance",
                "analysis_date"
            ],
            template="""Ti si ekspert za upravljanje rizikom u razvoju softvera.
Analiziraš GitHub repozitorijum i generišeš strukturisan izveštaj o rizicima razvoja.

PODACI O REPOZITORIJUMU:
- Naziv: {repo_name}
- Opis: {repo_description}
- Ukupno commit-ova: {total_commits}
- Ukupno grana: {total_branches}
- Feature grana (GitFlow): {feature_branches}
- Aktivnih dana razvoja: {active_days}
- Datum analize: {analysis_date}

ANALIZA COMMIT-OVA:
- Commit-ovi koji ukazuju na probleme: {risk_count} ({risk_ratio}% od ukupnih)
- Autori: {authors}
- Poslednjih 10 commit-ova: {recent_commits}
- Rizični commit-ovi: {risk_commits}

PULL REQUEST-OVI:
- Otvoreni PR-ovi: {open_prs}

INTEGRACIJA SA JIRA-OM:
- JIRA ključevi pronađeni u granama: {jira_keys}
- GitFlow usklađenost: {gitflow_compliance}

Generiši detaljan izveštaj o rizicima razvoja na srpskom jeziku u sledećem Markdown formatu:

# Izveštaj o rizicima razvoja — {repo_name}
**Datum analize:** {analysis_date}

## 1. Sažetak stanja projekta
[2-3 rečenice o ukupnom stanju projekta na osnovu podataka]

## 2. Identifikovani rizici

### 2.1 Tehnički rizici
[Navedi konkretne tehničke rizike na osnovu commit-ova, grana i PR-ova.
Format za svaki rizik:
- **[VISOK/SREDNJI/NIZAK] Naziv rizika:** Opis rizika i obrazloženje na osnovu podataka]

### 2.2 Procesni rizici
[Rizici vezani za razvojni proces, GitFlow, code review, itd.]

### 2.3 Vremenski rizici
[Rizici vezani za dinamiku razvoja i tempo commit-ova]

## 3. Pozitivni indikatori
[Navedi šta projekat radi dobro na osnovu podataka — bar 3 stavke]

## 4. Preporuke
[Konkretne, akcione preporuke za smanjenje identifikovanih rizika — numerisana lista]

## 5. Metrike
| Metrika | Vrednost | Ocena |
|---------|----------|-------|
| Ukupno commit-ova | {total_commits} |
| Aktivnih dana razvoja | {active_days} |
| Rizičnih commit-ova | {risk_ratio}% |
| GitFlow usklađenost | {gitflow_compliance} |
| JIRA integracija | {jira_keys} |

---
*Izveštaj generisan automatski uz pomoć AI agenta (model: {model_name})*
"""
        )

        # Zameni model_name u tekstu prompta pre kreiranja lanca
        prompt.template = prompt.template.replace("{model_name}", self.model_name)
        prompt.input_variables = [v for v in prompt.input_variables if v != "model_name"]

        parser = StrOutputParser()
        return prompt | self.llm | parser

    def analyze(self, processed_data: dict) -> str:
        
        # Pokreće AI analizu nad obrađenim podacima. Vraća strukturisan Markdown izveštaj.
        
        repo = processed_data.get("repository", {})
        metrics = processed_data.get("metrics", {})
        commit_analysis = processed_data.get("commit_analysis", {})
        branch_analysis = processed_data.get("branch_analysis", {})
        pr_analysis = processed_data.get("pr_analysis", {})
        recent_commits = processed_data.get("recent_commits", [])

        # Pripremi podatke za prompt
        recent_commits_text = "\n".join([
            f"  - [{c.get('sha', '')}] {c.get('message', '')} ({c.get('author', '')})"
            for c in recent_commits[:10]
        ]) or "Nema podataka"

        risk_commits_text = "\n".join([
            f"  - [{c.get('sha', '')}] {c.get('message', '')} [ključne reči: {', '.join(c.get('keywords', []))}]"
            for c in commit_analysis.get("risk_commits", [])
        ]) or "Nisu pronađeni rizični commit-ovi"

        authors_text = ", ".join([
            f"{a['name']} ({a['commits']} commit-ova)"
            for a in commit_analysis.get("authors", [])
        ]) or "Nema podataka"

        open_prs_text = "\n".join([
            f"  - #{pr.get('number', '')} {pr.get('title', '')} (grana: {pr.get('branch', '')})"
            for pr in pr_analysis.get("open_prs", [])
        ]) or "Nema otvorenih PR-ova"

        jira_keys = ", ".join(branch_analysis.get("jira_keys_found", [])) or "Nisu pronađeni JIRA ključevi u granama"

        gitflow = "Da" if branch_analysis.get("gitflow_compliance") else "Ne"

        # Pokreni LLM analizu
        result = self.chain.invoke({
            "repo_name": repo.get("full_name", "Nepoznat repozitorijum"),
            "repo_description": repo.get("description") or "Nije navedeno",
            "total_commits": metrics.get("total_commits", 0),
            "total_branches": metrics.get("total_branches", 0),
            "feature_branches": metrics.get("feature_branches", 0),
            "active_days": metrics.get("active_days", 0),
            "risk_count": commit_analysis.get("risk_count", 0),
            "risk_ratio": commit_analysis.get("risk_ratio", 0),
            "risk_commits": risk_commits_text,
            "authors": authors_text,
            "recent_commits": recent_commits_text,
            "open_prs": open_prs_text,
            "jira_keys": jira_keys,
            "gitflow_compliance": gitflow,
            "analysis_date": datetime.now().strftime("%d.%m.%Y %H:%M")
        })

        return result