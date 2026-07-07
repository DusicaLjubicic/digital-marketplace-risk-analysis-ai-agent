# AI Agent za analizu GitHub repozitorijuma i procenu rizika razvoja
# Predmet: Upravljanje rizikom u razvoju aplikacija elektronskog poslovanja

import os
import sys
import argparse
from dotenv import load_dotenv
from modules.github_client import GitHubClient
from modules.data_processor import DataProcessor
from modules.agent import RiskAnalysisAgent

load_dotenv()


def parse_args():
    parser = argparse.ArgumentParser(
        description="AI agent za analizu GitHub repozitorijuma i procenu rizika"
    )
    parser.add_argument(
        "--source",
        choices=["github", "file"],
        default="github",
        help="Izvor podataka: 'github' (GitHub API) ili 'file' (lokalni JSON fajl)"
    )
    parser.add_argument(
        "--owner",
        type=str,
        default=None,
        help="GitHub vlasnik repozitorijuma (npr. 'elab-development')"
    )
    parser.add_argument(
        "--repo",
        type=str,
        default=None,
        help="Naziv repozitorijuma"
    )
    parser.add_argument(
        "--input",
        type=str,
        default="data/sample_data.json",
        help="Putanja do JSON fajla (samo za --source file)"
    )
    parser.add_argument(
        "--model",
        type=str,
        default="llama3.2",
        help="Ollama model koji se koristi (default: llama3.2)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output/risk_report.md",
        help="Putanja za cuvanje izvestaja"
    )
    parser.add_argument(
        "--branch-filter",
        type=str,
        default=None,
        help="Filtriraj grane po kljucnoj reci (npr. 'feature')"
    )
    return parser.parse_args()


def interactive_mode() -> tuple:
    # Interaktivni unos kroz terminal.
    print("\n" + "="*60)
    print("  AI Agent za analizu GitHub repozitorijuma")
    print("  Procena rizika razvoja softvera")
    print("  Digital Marketplace Platform - URIZ 2025/26")
    print("="*60)

    print("\nIzvor podataka:")
    print("  1. GitHub API (preporuceno)")
    print("  2. Lokalni JSON fajl (za testiranje)")
    choice = input("\nIzberite opciju [1/2] (Enter za GitHub API): ").strip()
    source = "file" if choice == "2" else "github"

    owner = None
    repo = None
    input_file = "data/sample_data.json"

    if source == "github":
        default_owner = os.getenv("GITHUB_OWNER", "")
        default_repo = os.getenv("GITHUB_REPO", "")
        owner = input(f"\nGitHub vlasnik repozitorijuma [{default_owner}]: ").strip() or default_owner
        repo = input(f"Naziv repozitorijuma [{default_repo}]: ").strip() or default_repo
        if not owner or not repo:
            print("[GRESKA] Vlasnik i naziv repozitorijuma su obavezni.")
            sys.exit(1)
    else:
        input_file = input(f"\nPutanja do JSON fajla [data/sample_data.json]: ").strip() or "data/sample_data.json"

    model = input(f"\nOllama model [llama3.2]: ").strip() or "llama3.2"
    branch_filter = input("Filtriraj grane po kljucnoj reci (Enter za sve): ").strip() or None

    return source, owner, repo, input_file, model, branch_filter


def main():
    args = parse_args()

    if len(sys.argv) == 1:
        source, owner, repo, input_file, model, branch_filter = interactive_mode()
        output_file = args.output
    else:
        source = args.source
        owner = args.owner or os.getenv("GITHUB_OWNER")
        repo = args.repo or os.getenv("GITHUB_REPO")
        input_file = args.input
        model = args.model
        output_file = args.output
        branch_filter = args.branch_filter

    print(f"\n[INFO] Pokretanje agenta...")
    print(f"[INFO] Izvor: {source} | Model: {model}")

    # 1. Ucitavanje podataka
    try:
        client = GitHubClient(
            token=os.getenv("GITHUB_TOKEN"),
            owner=owner,
            repo=repo
        )
        if source == "github":
            if not owner or not repo:
                print("[GRESKA] Morate navesti --owner i --repo, ili ih podesiti u .env fajlu.")
                sys.exit(1)
            raw_data = client.fetch_repository_data()
        else:
            raw_data = client.load_from_file(input_file)
    except FileNotFoundError as e:
        print(f"[GRESKA] {e}")
        sys.exit(1)
    except (ValueError, PermissionError, ConnectionError, TimeoutError) as e:
        print(f"[GRESKA] {e}")
        sys.exit(1)
    except Exception as e:
        print(f"[GRESKA] Neocekivana greska pri ucitavanju podataka: {e}")
        sys.exit(1)

    # 2. Obrada podataka
    print("[INFO] Obrada i analiza podataka...")
    processor = DataProcessor()
    try:
        processed_data = processor.process(raw_data, branch_filter=branch_filter)
    except Exception as e:
        print(f"[GRESKA] Problem pri obradi podataka: {e}")
        sys.exit(1)

    metrics = processed_data.get("metrics", {})
    print(f"[INFO] Pronadjeno: {metrics.get('total_commits', 0)} commit-ova, "
          f"{metrics.get('total_branches', 0)} grana, "
          f"{metrics.get('total_prs', 0)} PR-ova")

    # 3. AI analiza
    print(f"[INFO] Pokrecem AI analizu sa modelom '{model}'...")
    print("[INFO] Ovo moze potrajati 30-60 sekundi...")

    agent = RiskAnalysisAgent(model=model)
    try:
        report = agent.analyze(processed_data)
    except Exception as e:
        print(f"[GRESKA] Problem sa LLM modelom: {e}")
        print("[SAVET] Proverite da li je Ollama pokrenuta: ollama serve")
        print(f"[SAVET] Proverite da li je model preuzet: ollama pull {model}")
        print("[SAVET] Lista dostupnih modela: ollama list")
        sys.exit(1)

    # 4. Cuvanje izvestaja
    os.makedirs(os.path.dirname(output_file) if os.path.dirname(output_file) else ".", exist_ok=True)
    try:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"\n[USPEH] Izvestaj sacuvan u: {output_file}")
    except Exception as e:
        print(f"[UPOZORENJE] Nije moguce sacuvati fajl: {e}")

    # 5. Prikaz u terminalu
    print("\n" + "="*60)
    print(report)
    print("="*60)


if __name__ == "__main__":
    main()
