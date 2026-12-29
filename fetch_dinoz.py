#!/usr/bin/env python3
"""
Fetch DinoRPG player data from the API.

Usage:
    python3 fetch_dinoz.py skills --host <url> --session <cookie>

Le cookie de session se lit dans Firefox :
  F12 → Stockage → Cookies → chercher "drpg-session" (ou __Host-drpg-session en prod)
  Copier la valeur (format : <playerId>.<secret>)
"""

import argparse
import json
import sys
from pathlib import Path

import requests

SCRIPT_DIR = Path(__file__).parent
SKILL_MAP_PATH = SCRIPT_DIR / "skill_map.json"


def load_skill_map() -> dict[str, str]:
    with open(SKILL_MAP_PATH) as f:
        return json.load(f)


def make_session(host: str, session_cookie: str) -> requests.Session:
    s = requests.Session()
    # Le backend accepte drpg-session (dev HTTP) ou __Host-drpg-session (prod HTTPS)
    cookie_name = "__Host-drpg-session" if host.startswith("https") else "drpg-session"
    s.cookies.set(cookie_name, session_cookie, domain=host.split("://", 1)[-1].split("/")[0])
    s.headers["Accept"] = "application/json"
    s.headers["Content-Type"] = "application/json"
    s.base_url = host.rstrip("/")
    return s


def api_get(session: requests.Session, path: str) -> dict:
    url = f"{session.base_url}{path}"
    resp = session.get(url)
    if resp.status_code == 401:
        print("  401 Unauthorized — vérifier la valeur du cookie drpg-session", file=sys.stderr)
        sys.exit(1)
    if not resp.ok:
        body = resp.text[:200]
        print(f"  {resp.status_code} sur {path} : {body}", file=sys.stderr)
        sys.exit(1)
    return resp.json()


def fetch_dinoz_list(session: requests.Session) -> list[dict]:
    """Returns [{id, name, display, level, ...}, ...]"""
    data = api_get(session, "/api/v1/player/dinozList")
    # The endpoint returns an array directly or wrapped in a key — handle both
    if isinstance(data, list):
        return data
    # Try common wrapper keys
    for key in ("dinozs", "dinozList", "data"):
        if key in data and isinstance(data[key], list):
            return data[key]
    print(f"  Unexpected dinozList shape: {list(data.keys())}", file=sys.stderr)
    sys.exit(1)


def fetch_dinoz_fiche(session: requests.Session, dinoz_id: int) -> dict:
    return api_get(session, f"/api/v1/dinoz/fiche/{dinoz_id}")


def skills_to_names(skill_entries: list[dict], skill_map: dict[str, str]) -> list[str]:
    """Map [{skillId, state}] to display names, skipping unknown IDs."""
    names = []
    for entry in skill_entries:
        sid = str(entry.get("skillId", ""))
        name = skill_map.get(sid)
        if name:
            names.append(name)
        else:
            print(f"    Skill ID {sid} not in skill_map (skill récent ?)", file=sys.stderr)
    return names


def gen_store_id(dinoz_id: int) -> str:
    return f"api-{dinoz_id}"


def cmd_skills(session: requests.Session, args: argparse.Namespace) -> None:
    skill_map = load_skill_map()

    print("Récupération de la liste des dinoz…")
    dinoz_list = fetch_dinoz_list(session)
    print(f"  {len(dinoz_list)} dinoz trouvé(s)")

    active = [d for d in dinoz_list if d.get("unavailableReason") != "sacrificed"]
    skipped = len(dinoz_list) - len(active)
    if skipped:
        print(f"  {skipped} dinoz sacrifié(s) ignoré(s)")

    store_dinozs = []
    for dinoz in active:
        dinoz_id = dinoz["id"]
        dinoz_name = dinoz.get("name", f"Dinoz #{dinoz_id}")
        print(f"  Fiche de {dinoz_name} (#{dinoz_id})…")

        fiche = fetch_dinoz_fiche(session, dinoz_id)
        skill_entries = fiche.get("skills", [])
        learned = skills_to_names(skill_entries, skill_map)
        print(f"    {len(learned)} compétences mappées")

        store_dinozs.append({
            "id": gen_store_id(dinoz_id),
            "name": dinoz_name,
            "learned": learned,
        })

    store = {
        "dinozs": store_dinozs,
        "activeId": store_dinozs[0]["id"] if store_dinozs else None,
    }

    out_path = Path(args.out)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(store, f, ensure_ascii=False, indent=2)

    print(f"\nFichier écrit : {out_path}")
    print("\nPour importer dans la page, colle ceci dans la console du navigateur :")
    print(f'  localStorage.setItem("dinorpg_tracker", JSON.stringify({json.dumps(store, ensure_ascii=False)}))')
    print("  puis recharge la page.")


def cmd_missions(session: requests.Session, args: argparse.Namespace) -> None:
    raise NotImplementedError("La commande missions n'est pas encore implémentée.")


def main():
    parser = argparse.ArgumentParser(description="Fetch DinoRPG player data from the API")
    parser.add_argument("--host", default="https://dinorpg.eternaltwin.org", help="API base URL")
    parser.add_argument(
        "--session", required=True,
        help="Valeur du cookie drpg-session (F12 → Stockage → Cookies dans Firefox)"
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    p_skills = subparsers.add_parser("skills", help="Exporter les compétences des dinoz")
    p_skills.add_argument("--out", default=str(SCRIPT_DIR / "dinorpg_store.json"), help="Output file")

    subparsers.add_parser("missions", help="Exporter l'état des missions")

    args = parser.parse_args()

    session = make_session(args.host, args.session)
    print(f"Connexion à {args.host}")

    if args.command == "skills":
        cmd_skills(session, args)
    elif args.command == "missions":
        cmd_missions(session, args)


if __name__ == "__main__":
    main()
