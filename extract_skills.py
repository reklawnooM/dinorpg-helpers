#!/usr/bin/env python3
"""
Extract skill data from the dinoRPG codebase (SkillList.mts + fr.json)
and generate skill_data.json for use in dinorpg_arbre.html.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
DEFAULT_REPO = Path("../eternaltwin/dinoRPG")

parser = argparse.ArgumentParser(
    description="Extrait les compétences depuis le repo eternaltwin/dinoRPG"
)
parser.add_argument(
    "--dinorpg-source-path",
    type=Path,
    default=DEFAULT_REPO,
    metavar="PATH",
    help=f"Chemin vers le repo eternaltwin/dinoRPG (défaut : {DEFAULT_REPO})",
)
args = parser.parse_args()

REPO      = args.dinorpg_source_path
SKILLLIST = REPO / "core/src/models/dinoz/SkillList.mts"
FR_JSON   = REPO / "ed-ui/src/i18n/locales/fr.json"

if not SKILLLIST.exists():
    print(f"Erreur : fichier introuvable : {SKILLLIST}", file=sys.stderr)
    print(f"  → Vérifier le chemin du repo ou utiliser --dinorpg-source-path", file=sys.stderr)
    sys.exit(1)

ELEMENT_FR = {
    "FIRE":      "Feu",
    "WOOD":      "Bois",
    "WATER":     "Eau",
    "LIGHTNING": "Foudre",
    "AIR":       "Air",
    "VOID":      "Vide",
}

TYPE_LABEL = {
    "P": "Permanent",
    "E": "Évènement",
    "A": "Attaque",
    "S": "Spécial",
    "C": "Collecte",
    "U": "Unique",
    "I": "Invocation",
}

RACE_LABEL = {
    "MOUEFFE": "Moueffe", "PIGMOU": "Pigmou", "WINKS": "Winks",
    "PLANAILLE": "Planaille", "CASTIVORE": "Castivore", "ROCKY": "Rocky",
    "PTEROZ": "Ptéroz", "NUAGOZ": "Nuagoz", "SIRAIN": "Sirain",
    "HIPPOCLAMP": "Hippoclamp", "GORILLOZ": "Gorilloz", "WANWAN": "Wanwan",
    "SANTAZ": "Santaz", "FEROSS": "Feross", "KABUKI": "Kabuki",
    "MAHAMUTI": "Mahamuti", "SOUFFLET": "Soufflet", "TOUFUFU": "Toufufu",
    "QUETZU": "Quetzu", "SMOG": "Smog", "TRICERAGNON": "Triceragnon",
}

# ── Load source files ─────────────────────────────────────────────────────────

with open(SKILLLIST) as f:
    src = f.read()

with open(FR_JSON) as f:
    i18n = json.load(f)

fr_names = i18n["skill"]["name"]       # camelCase → French name
fr_descs = i18n["skill"].get("description", {})  # camelCase → French description

# ── 1. Parse Skill enum → {ENUM_NAME: numeric_id} ────────────────────────────

skill_enum = {}
in_enum = False
for line in src.splitlines():
    if re.match(r'^export enum Skill\b', line):
        in_enum = True
        continue
    if in_enum:
        if line.startswith('}'):
            break
        m = re.match(r'^\s+([A-Z][A-Z0-9_]+)\s*=\s*(\d+)', line)
        if m:
            skill_enum[m.group(1)] = int(m.group(2))

print(f"Parsed {len(skill_enum)} skill enum entries", file=sys.stderr)

# Reverse: id → enum name
id_to_enum = {v: k for k, v in skill_enum.items()}

# ── 2. Parse skillList entries ────────────────────────────────────────────────
# We walk the file looking for `[Skill.XXX]: {` blocks.

skills_raw = {}   # enum_name → dict of parsed fields

lines = src.splitlines()
i = 0
while i < len(lines):
    m = re.match(r'^\s+\[Skill\.([A-Z][A-Z0-9_]+)\]:\s*\{', lines[i])
    if m:
        enum_name = m.group(1)
        # Collect lines until the matching closing `},`
        depth = 1
        block_lines = []
        i += 1
        while i < len(lines) and depth > 0:
            l = lines[i]
            depth += l.count('{') - l.count('}')
            block_lines.append(l)
            i += 1
        # Parse key fields from block_lines
        entry = {"enum": enum_name}
        for bl in block_lines:
            # name: 'CamelCase',
            m2 = re.match(r"\s+name:\s+'([^']+)'", bl)
            if m2:
                entry["name"] = m2.group(1)
            # type: SkillType.X,
            m2 = re.match(r"\s+type:\s+SkillType\.([A-Z])", bl)
            if m2:
                entry["type"] = m2.group(1)
            # element: [ElementType.FIRE, ...],
            m2 = re.search(r'element:\s+\[([^\]]*)\]', bl)
            if m2:
                elems = re.findall(r'ElementType\.([A-Z]+)', m2.group(1))
                entry["element"] = elems
            # tree: SkillTreeType.VANILLA / ETHER
            m2 = re.match(r"\s+tree:\s+SkillTreeType\.(\w+)", bl)
            if m2:
                entry["tree"] = m2.group(1)
            # unlockedFrom: [Skill.X, Skill.Y, ...]
            m2 = re.search(r'unlockedFrom:\s+\[([^\]]*)\]', bl)
            if m2:
                parents = re.findall(r'Skill\.([A-Z][A-Z0-9_]+)', m2.group(1))
                entry["unlockedFrom"] = parents
            # isSphereSkill: true/false
            m2 = re.match(r"\s+isSphereSkill:\s+(true|false)", bl)
            if m2:
                entry["isSphereSkill"] = m2.group(1) == "true"
            # raceId: [RaceEnum.XXX, ...]
            m2 = re.search(r'raceId:\s+\[([^\]]*)\]', bl)
            if m2:
                races = re.findall(r'RaceEnum\.([A-Z]+)', m2.group(1))
                entry["raceId"] = races
        skills_raw[enum_name] = entry
    else:
        i += 1

print(f"Parsed {len(skills_raw)} skill list entries", file=sys.stderr)

# ── 3. Build lookup: camelCase name → French name ─────────────────────────────

# Some sphere chains share a parent chain: detect by looking at the data
# Build: enum_name → French name (or fallback to camelCase)
def french_name(entry):
    camel = entry.get("name", "")
    return fr_names.get(camel, camel)

def french_desc(entry):
    camel = entry.get("name", "")
    raw = fr_descs.get(camel, "")
    # Strip markdown bold markers
    return re.sub(r'\*\*([^*]+)\*\*', r'\1', raw)

# ── 4. Build inversion: enum_name → list of child enum_names ─────────────────

children_of = {k: [] for k in skills_raw}
for enum_name, entry in skills_raw.items():
    for parent in entry.get("unlockedFrom", []):
        if parent in children_of:
            children_of[parent].append(enum_name)

# ── 5. Determine sphere group for sphere skills ────────────────────────────────
# A sphere "chain" = isSphereSkill=true skills connected by unlockedFrom.
# Find roots of sphere chains, number them 1..N.

sphere_roots = []
sphere_group_map = {}  # enum_name → "sphere_N"

for enum_name, entry in skills_raw.items():
    if not entry.get("isSphereSkill"):
        continue
    parents = entry.get("unlockedFrom", [])
    # Check if any parent is also a sphere skill
    has_sphere_parent = any(
        skills_raw.get(p, {}).get("isSphereSkill") for p in parents
    )
    if not has_sphere_parent:
        sphere_roots.append(enum_name)

sphere_roots.sort(key=lambda n: skill_enum.get(n, 0))

for idx, root in enumerate(sphere_roots, 1):
    # BFS to label all skills in this chain
    queue = [root]
    while queue:
        cur = queue.pop(0)
        sphere_group_map[cur] = f"sphere_{idx}"
        for child in children_of.get(cur, []):
            if skills_raw.get(child, {}).get("isSphereSkill"):
                queue.append(child)

print(f"Found {len(sphere_roots)} sphere chains", file=sys.stderr)

# ── 6. Determine display element and level ────────────────────────────────────

def display_element(entry):
    if entry.get("isSphereSkill") or entry.get("raceId"):
        return "Spécial"
    tree = entry.get("tree", "VANILLA")
    if tree == "ETHER":
        return "Éther"
    elems = entry.get("element", ["FIRE"])
    first = elems[0]
    if first == "VOID":
        return "Spécial"  # void/demon skills go in Spécial tab
    return ELEMENT_FR.get(first, "Spécial")

def display_level(enum_name, entry):
    if entry.get("raceId"):
        # Use race name as level (first race)
        races = entry["raceId"]
        return RACE_LABEL.get(races[0], races[0])
    skill_id = skill_enum.get(enum_name, 0)
    # 3rd digit = column = tier level
    tier = (skill_id % 1000) // 100
    return tier if tier > 0 else "-"

# ── 7. Build DATA.skills array ────────────────────────────────────────────────

# Skills never exposed in the game UI: ether tree (not shown in SkillTrees.vue)
# and LIMITE_BRISEE (ghost skill, never granted by any NPC/quest)
SKIP_TREES = {"ETHER"}
SKIP_SKILLS = {"LIMITE_BRISEE"}

# Skills inactive in the current game: Mmex NPC is disabled (condition: ACTIVE=false)
# COMPETENCE_DOUBLE is granted by Mmex; the 10 "double" skills require it as prereq.
INACTIVE_SKILLS = {
    "COMPETENCE_DOUBLE",
    "SPRINT",          # unlockedFrom: KAMIKAZE + VOIE_DE_KAOS + COMPETENCE_DOUBLE
    "VENDETTA",        # unlockedFrom: VENGEANCE + TALON_DACHILLE + COMPETENCE_DOUBLE
    "ARMURE_DE_BASALTE", # unlockedFrom: WAIKIKIDO + COCON + COMPETENCE_DOUBLE
    "MAITRE_ELEMENTAIRE", # unlockedFrom: COMBUSTION + ZERO_ABSOLU + COMPETENCE_DOUBLE
    "CHOC",            # unlockedFrom: ETAT_PRIMAL + VOIE_DE_GAIA + COMPETENCE_DOUBLE
    "BULLE",           # unlockedFrom: SAPEUR + FORME_VAPOREUSE + COMPETENCE_DOUBLE
    "INCREVABLE",      # unlockedFrom: CLONE_AQUEUX + RESISTANCE_A_LA_MAGIE + COMPETENCE_DOUBLE
    "SURCHARGE",       # unlockedFrom: ELASTICITE + ADRENALINE + COMPETENCE_DOUBLE
    "ELECTROLYSE",     # unlockedFrom: FOUDRE + MARECAGE + COMPETENCE_DOUBLE
    "SECOUSSE",        # unlockedFrom: PAUME_EJECTABLE + INSTINCT_SAUVAGE + COMPETENCE_DOUBLE
}

output_skills = []

for enum_name, entry in skills_raw.items():
    # Skip if no camelCase name (shouldn't happen)
    if "name" not in entry:
        continue
    # Skip admin/monster-only skills (IDs >= 90000)
    skill_id = skill_enum.get(enum_name, 0)
    if skill_id >= 90000:
        continue
    # Skip ether tree and specific ghost skills
    if entry.get("tree") in SKIP_TREES:
        continue
    if enum_name in SKIP_SKILLS:
        continue
    elems = entry.get("element", [])

    fr_nm = french_name(entry)
    fr_dc = french_desc(entry)
    skill_type = entry.get("type", "P")
    elem = display_element(entry)
    lvl = display_level(enum_name, entry)

    # prereq: first parent's French name (if any)
    parents = entry.get("unlockedFrom", [])
    prereq = None
    for p in parents:
        if p in skills_raw:
            prereq = french_name(skills_raw[p])
            break

    # unlocks: French names of children
    unlocks = [french_name(skills_raw[c]) for c in children_of.get(enum_name, []) if c in skills_raw]

    skill_obj = {
        "name": fr_nm,
        "element": elem,
        "description": fr_dc,
        "type": skill_type,
        "type_label": TYPE_LABEL.get(skill_type, skill_type),
        "level": lvl,
        "prereq": prereq,
        "unlocks": unlocks,
    }
    if enum_name in INACTIVE_SKILLS:
        skill_obj["inactive"] = True

    if enum_name in sphere_group_map:
        skill_obj["sphere_group"] = sphere_group_map[enum_name]

    # Add tree info for display (optional marker)
    tree = entry.get("tree")
    if tree == "ETHER":
        skill_obj["tree"] = "Ether"

    output_skills.append(skill_obj)

print(f"Generated {len(output_skills)} skills", file=sys.stderr)

# ── 8. Build final DATA object ────────────────────────────────────────────────

# Collect unique elements for tabs
all_elements = []
seen = set()
element_order = ["Feu", "Bois", "Eau", "Foudre", "Air", "Éther", "Spécial"]
for e in element_order:
    if any(s["element"] == e for s in output_skills):
        all_elements.append(e)

data = {
    "meta": {
        "source": "DinoRPG codebase — core/src/models/dinoz/SkillList.mts",
        "elements": all_elements,
        "types": {t: l for t, l in TYPE_LABEL.items()},
    },
    "skills": output_skills,
}

# Output skill_data.json
out_path = HERE / "skill_data.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
print(f"Written to {out_path}", file=sys.stderr)

# Output skill_map.json (id → French name, for all skills including admin/monster)
skill_map = {}
for enum_name, entry in skills_raw.items():
    skill_id = skill_enum.get(enum_name)
    if skill_id is None:
        continue
    camel = entry.get("name", "")
    fr_nm = fr_names.get(camel, camel)
    skill_map[str(skill_id)] = fr_nm

sm_path = HERE / "skill_map.json"
with open(sm_path, "w", encoding="utf-8") as f:
    json.dump(skill_map, f, ensure_ascii=False, indent=2, sort_keys=True)
print(f"Written to {sm_path} ({len(skill_map)} entries)", file=sys.stderr)
