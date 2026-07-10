"""
Modul za AI logiku — LangChain agent sa Ollama LLM modelom.
Analizira GitHub podatke i generiše strukturisan izveštaj o rizicima.
"""

from datetime import datetime
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser


class RiskAnalysisAgent:
    """
    AI agent koji analizira GitHub podatke i procenjuje rizike razvoja.
    Koristi LangChain sa Ollama lokalnim LLM modelom.
    """

    def __init__(self, model: str = "llama3.2"):
        self.model_name = model
        self.llm = self._init_llm()
        self.chain = self._build_chain()

    def _init_llm(self) -> OllamaLLM:
        return OllamaLLM(
            model=self.model_name,
            temperature=0.3,
            timeout=120
        )

    def _build_chain(self):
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
                "analysis_date",
                "ocena_rizicnih",
                "ocena_gitflow",
                "ocena_jira"
            ],
            template="""Ti si ekspert za upravljanje rizikom u razvoju softvera.
Analiziras GitHub repozitorijum i generises strukturisan izvestaj o rizicima razvoja.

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
- Rizicni commit-ovi: {risk_commits}

PULL REQUEST-OVI:
- Otvoreni PR-ovi: {open_prs}

INTEGRACIJA SA JIRA-OM:
- JIRA kljucevi pronadjeni: {jira_keys}
- GitFlow uskladjenost: {gitflow_compliance}

Generisi detaljan izvestaj o rizicima razvoja na srpskom jeziku u sledecem Markdown formatu:

# Izvestaj o rizicima razvoja — {repo_name}
**Datum analize:** {analysis_date}

## 1. Sazetak stanja projekta
[2-3 recenice o ukupnom stanju projekta na osnovu podataka]

## 2. Identifikovani rizici

### 2.1 Tehnicki rizici
[Navedi konkretne tehnicke rizike na osnovu commit-ova, grana i PR-ova.
Format za svaki rizik:
- **[VISOK/SREDNJI/NIZAK] Naziv rizika:** Opis rizika i obrazlozenje na osnovu podataka]

### 2.2 Procesni rizici
[Rizici vezani za razvojni proces, GitFlow, code review, itd.]

### 2.3 Vremenski rizici
[Rizici vezani za dinamiku razvoja i tempo commit-ova]

## 3. Pozitivni indikatori
[Navedi sta projekat radi dobro na osnovu podataka — bar 3 stavke]

## 4. Preporuke
[Konkretne, akcione preporuke za smanjenje identifikovanih rizika — numerisana lista]

## 5. Metrike
| Metrika | Vrednost | Ocena |
|---------|----------|-------|
| Ukupno commit-ova | {total_commits} | Informativno |
| Aktivnih dana razvoja | {active_days} | Informativno |
| Rizicnih commit-ova | {risk_ratio}% | {ocena_rizicnih} |
| GitFlow uskladjenost | {gitflow_compliance} | {ocena_gitflow} |
| JIRA integracija | {jira_keys} | {ocena_jira} |

---
*Izvestaj generisan automatski uz pomoc AI agenta (model: {model_name})*
"""
        )

        prompt.template = prompt.template.replace("{model_name}", self.model_name)
        prompt.input_variables = [v for v in prompt.input_variables if v != "model_name"]

        parser = StrOutputParser()
        return prompt | self.llm | parser

    def _oceni_rizicne(self, risk_ratio: float) -> str:
        """Racuna ocenu na osnovu procenta rizicnih commit-ova."""
        if risk_ratio < 15:
            return "Dobro"
        elif risk_ratio < 30:
            return "Srednje"
        else:
            return "Lose"

    def _oceni_gitflow(self, gitflow: bool) -> str:
        """Ocenjuje GitFlow uskladjenost."""
        return "Dobro" if gitflow else "Lose"

    def _oceni_jira(self, jira_keys: list) -> str:
        """Ocenjuje JIRA integraciju."""
        return "Dobro" if jira_keys else "Lose"

    def analyze(self, processed_data: dict) -> str:
        repo = processed_data.get("repository", {})
        metrics = processed_data.get("metrics", {})
        commit_analysis = processed_data.get("commit_analysis", {})
        branch_analysis = processed_data.get("branch_analysis", {})
        pr_analysis = processed_data.get("pr_analysis", {})
        recent_commits = processed_data.get("recent_commits", [])

        recent_commits_text = "\n".join([
            f"  - [{c.get('sha', '')}] {c.get('message', '')} ({c.get('author', '')})"
            for c in recent_commits[:10]
        ]) or "Nema podataka"

        risk_commits_text = "\n".join([
            f"  - [{c.get('sha', '')}] {c.get('message', '')} [kljucne reci: {', '.join(c.get('keywords', []))}]"
            for c in commit_analysis.get("risk_commits", [])
        ]) or "Nisu pronadjeni rizicni commit-ovi"

        authors_text = ", ".join([
            f"{a['name']} ({a['commits']} commit-ova)"
            for a in commit_analysis.get("authors", [])
        ]) or "Nema podataka"

        open_prs_text = "\n".join([
            f"  - #{pr.get('number', '')} {pr.get('title', '')} (grana: {pr.get('branch', '')})"
            for pr in pr_analysis.get("open_prs", [])
        ]) or "Nema otvorenih PR-ova"

        jira_keys_list = branch_analysis.get("jira_keys_found", [])
        jira_keys_text = ", ".join(jira_keys_list) if jira_keys_list else "Nisu pronadjeni JIRA kljucevi"

        gitflow_bool = branch_analysis.get("gitflow_compliance", False)
        gitflow_text = "Da" if gitflow_bool else "Ne"

        risk_ratio = commit_analysis.get("risk_ratio", 0)

        # Ocene se racunaju u kodu, ne od strane LLM-a
        ocena_rizicnih = self._oceni_rizicne(risk_ratio)
        ocena_gitflow = self._oceni_gitflow(gitflow_bool)
        ocena_jira = self._oceni_jira(jira_keys_list)

        result = self.chain.invoke({
            "repo_name": repo.get("full_name", "Nepoznat repozitorijum"),
            "repo_description": repo.get("description") or "Nije navedeno",
            "total_commits": metrics.get("total_commits", 0),
            "total_branches": metrics.get("total_branches", 0),
            "feature_branches": metrics.get("feature_branches", 0),
            "active_days": metrics.get("active_days", 0),
            "risk_count": commit_analysis.get("risk_count", 0),
            "risk_ratio": risk_ratio,
            "risk_commits": risk_commits_text,
            "authors": authors_text,
            "recent_commits": recent_commits_text,
            "open_prs": open_prs_text,
            "jira_keys": jira_keys_text,
            "gitflow_compliance": gitflow_text,
            "analysis_date": datetime.now().strftime("%d.%m.%Y %H:%M"),
            "ocena_rizicnih": ocena_rizicnih,
            "ocena_gitflow": ocena_gitflow,
            "ocena_jira": ocena_jira
        })

        return result