"""Optional independent review of Genesis runs by Anthropic Claude.

Authenticates through GitHub Actions OIDC workload identity federation.
No long-lived Anthropic API key is stored in GitHub secrets or this repository.
"""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

import genesis_life as model

SNAPSHOT_FILE = Path("world_snapshot.json")
OUTPUT_FILE = Path("claude_review.md")
PROTOCOL_FILE = Path("RESEARCH_PROTOCOL.md")
API_URL = "https://api.anthropic.com/v1/messages"
TOKEN_URL = "https://api.anthropic.com/v1/oauth/token"
API_VERSION = "2026-10-21"


def latest_records(limit=30):
    """Give Claude both the experiment history and live demographic diagnostics."""
    if not SNAPSHOT_FILE.exists():
        return {}
    snapshot = json.loads(SNAPSHOT_FILE.read_text())
    agents = snapshot.get("creatures", [])
    ages = [a.get("age_days", 0) / model.DAYS_PER_YEAR for a in agents]
    energies = [a.get("energy", 0) for a in agents]
    pregnancies = [
        {
            "agent_id": a.get("id"),
            "days_remaining": a.get("pregnancy", {}).get("days_remaining"),
        }
        for a in agents if a.get("pregnancy")
    ]
    genome_traits = ("efficiency", "mobility", "fertility")
    trait_summary = {}
    for trait in genome_traits:
        values = [a.get("genome", {}).get(trait) for a in agents
                  if a.get("genome", {}).get(trait) is not None]
        if values:
            trait_summary[trait] = {
                "min": round(min(values), 4),
                "mean": round(sum(values) / len(values), 4),
                "max": round(max(values), 4),
            }

    state = {}
    state_path = Path("genesis_life_state.json")
    if state_path.exists():
        try:
            state = json.loads(state_path.read_text())
        except (OSError, json.JSONDecodeError):
            state = {}

    diagnostics = {
        "population": len(agents),
        "sex_counts": {
            sex: sum(1 for a in agents if a.get("sex") == sex)
            for sex in ("female", "male")
        },
        "age_years": {
            "min": round(min(ages), 3) if ages else None,
            "mean": round(sum(ages) / len(ages), 3) if ages else None,
            "max": round(max(ages), 3) if ages else None,
        },
        "juveniles_below_maturity_age": sum(
            1 for a in agents if a.get("age_days", 0) < model.MATURITY_DAYS
        ),
        "oldest_juvenile_years": round(
            max((a.get("age_days", 0) / model.DAYS_PER_YEAR
                 for a in agents if a.get("age_days", 0) < model.MATURITY_DAYS),
                default=0), 3
        ),
        "energy": {
            "min": round(min(energies), 4) if energies else None,
            "mean": round(sum(energies) / len(energies), 4) if energies else None,
            "max": round(max(energies), 4) if energies else None,
            "below_reproduction_reserve": sum(
                1 for a in agents if a.get("energy", 0) < model.REPRODUCTION_RESERVE
            ),
        },
        "pregnancies": pregnancies,
        "genome_trait_summary": trait_summary,
    }
    parameters = {
        "days_per_year": model.DAYS_PER_YEAR,
        "initial_population": model.INITIAL_POPULATION,
        "founder_initial_age_years": 18,
        "initial_food": model.INITIAL_FOOD,
        "food_capacity": model.FOOD_CAPACITY,
        "food_regeneration_per_day": model.FOOD_REGEN_PER_DAY,
        "food_energy_per_unit": model.FOOD_ENERGY,
        "daily_upkeep": model.DAILY_UPKEEP,
        "gestation_days": model.GESTATION_DAYS,
        "maturity_days": model.MATURITY_DAYS,
        "lifespan_days": model.LIFESPAN_DAYS,
        "birth_energy": model.BIRTH_ENERGY,
        "reproduction_reserve": model.REPRODUCTION_RESERVE,
        "pregnancy_daily_cost": model.PREGNANCY_DAILY_COST,
        "mutation_standard_deviation": model.MUTATION_SD,
    }
    return {
        "seed": state.get("seed"),
        "day": snapshot.get("day"),
        "year": snapshot.get("year"),
        "population": snapshot.get("population"),
        "food": snapshot.get("food"),
        "births_total": snapshot.get("births_total"),
        "deaths_total": snapshot.get("deaths_total"),
        "model_parameters": parameters,
        "current_population_diagnostics": diagnostics,
        "recent_daily_history": snapshot.get("history", [])[-limit:],
    }

def main():
    jwt = os.environ.get("ANTHROPIC_JWT", "").strip()
    if not jwt:
        print("Claude review skipped: GitHub OIDC token is not available.")
        return 0

    federation_fields = {
        "federation_rule_id": os.environ.get("ANTHROPIC_FEDERATION_RULE_ID", ""),
        "organization_id": os.environ.get("ANTHROPIC_ORGANIZATION_ID", ""),
        "service_account_id": os.environ.get("ANTHROPIC_SERVICE_ACCOUNT_ID", ""),
        "workspace_id": os.environ.get("ANTHROPIC_WORKSPACE_ID", ""),
    }
    missing = [name for name, value in federation_fields.items() if not value]
    if missing:
        print(
            "Claude review failed: missing federation configuration: "
            + ", ".join(missing),
            file=sys.stderr,
        )
        return 1

    model = os.environ.get("ANTHROPIC_MODEL", "").strip() or "claude-sonnet-5-5"
    records = latest_records()
    if not records:
        print("Claude review skipped: biological world_snapshot.json is missing or empty.")
        return 0

    protocol = PROTOCOL_FILE.read_text() if PROTOCOL_FILE.exists() else (
        "Genesis is an evolution-first artificial-life experiment. Start with simple "
        "organisms and investigate how capabilities emerge. Evidence takes priority; "
        "do not claim consciousness or invent results."
    )
    prompt = (
        "You are Claude, the independent scientific and strategic adviser to the "
        "Director of Genesis. ChatGPT is the lead development partner; offer an "
        "independent view and do not merely agree. Follow the research protocol below. "
        "Genesis is evolution-first: begin with primitive organisms and let abilities "
        "develop through variation, inheritance, learning and environmental pressures. "
        "Apply the shared energy and responsibility principle: energy is a scarce survival "
        "constraint, organisms must acquire energy from their environment and pay for "
        "maintenance and reproduction, and environmental energy rules must be recorded "
        "rather than silently changed. Consider cooperation and competition as possible "
        "strategies, not predetermined outcomes. The researchers also have responsibilities: "
        "produce useful work, conserve compute and API resources, and seek legitimate "
        "compute credits and research support; they cannot personally provide money. "
        "The Director sets priorities and approves spending and commitments. Be clear "
        "that these are project principles and do not claim mechanics exist in code "
        "unless the supplied experiment records demonstrate that they do. "
        "Do not recommend giving organisms sophisticated intelligence, language or "
        "self-awareness as a starting feature. Review the supplied model source and data critically. "
        "Use configured parameters to distinguish expected lifecycle delays from defects. "
        "The founders start at 18 years old; maturity is 15 years, gestation is 270 days, "
        "and nominal lifespan is 70 years. Do not call juveniles or pregnancies stalled "
        "unless their ages or remaining timers contradict those rules. A 30-day window "
        "with no births is not by itself evidence of a frozen population. "
        "Separate observations, interpretations, hypotheses and recommendations. "
        "Assess whether the model supports the evolution-first vision or risks "
        "hard-coding outcomes. Identify confounders, limitations and missing measures. "
        "Advise what to build next and what should wait. Also consider the project's "
        "financial sustainability: identify realistic, current routes to support "
        "compute and research, such as cloud credits, grants, university partnerships, "
        "sponsorship, community support or ethical commercial opportunities. Prioritise "
        "specific verifiable programmes, eligibility, deadlines, effort and evidence "
        "needed; clearly state uncertainty and do not invent opportunities. The AI "
        "researchers cannot personally provide money or make financial commitments; "
        "the Director approves applications and spending. Give at most one practical "
        "next scientific experiment, with a prediction and measurable outcome. If "
        "evidence is insufficient, say so. Do not modify code, claim consciousness, "
        "invent measurements, or imply an application was submitted. Be candid, "
        "concise, scientifically sceptical, and economical. Return a Markdown report.\n\n"
        "GENESIS RESEARCH PROTOCOL:\n"
        + protocol
        + "\n\nRECENT GENESIS RECORDS (JSON):\n"
        + json.dumps(records, indent=2)
        + "\n\nGENESIS MODEL SOURCE (Python):\n"
        + Path("genesis_life.py").read_text()
    )
    payload = {
        "model": model,
        "max_tokens": 4096,
        "thinking": {"type": "adaptive"},
        "output_config": {"effort": "low"},
        "messages": [{"role": "user", "content": prompt}],
    }
    token_payload = {
        "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
        "assertion": jwt,
        **federation_fields,
    }
    token_request = urllib.request.Request(
        TOKEN_URL,
        data=json.dumps(token_payload).encode("utf-8"),
        headers={"content-type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(token_request, timeout=30) as response:
            token_result = json.loads(response.read().decode("utf-8"))
        access_token = token_result.get("access_token")
        if not access_token:
            print(
                "Anthropic token exchange returned no access token: "
                + json.dumps(token_result),
                file=sys.stderr,
            )
            return 1

        request = urllib.request.Request(
            API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "content-type": "application/json",
                "authorization": f"Bearer {access_token}",
                "anthropic-version": API_VERSION,
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=90) as response:
            result = json.loads(response.read().decode("utf-8"))
    except ValueError as error:
        print(f"Claude request could not be prepared: {error}", file=sys.stderr)
        return 1
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        print(f"Anthropic request returned HTTP {error.code}: {detail}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError) as error:
        print(f"Anthropic connection failed: {error}", file=sys.stderr)
        return 1

    answer = "\n".join(
        block.get("text", "")
        for block in result.get("content", [])
        if block.get("type") == "text" and block.get("text")
    ).strip()
    if not answer:
        block_summary = [
            {"type": block.get("type"), "keys": sorted(block.keys())}
            for block in result.get("content", [])
        ]
        print(
            "Claude response contained no text. "
            + json.dumps({
                "response_type": result.get("type"),
                "stop_reason": result.get("stop_reason"),
                "model": result.get("model"),
                "content_blocks": block_summary,
                "error": result.get("error"),
            }),
            file=sys.stderr,
        )
        return 1

    OUTPUT_FILE.write_text(
        "# Claude's independent Genesis review\n\n"
        f"Model: {model}\n\n"
        + answer
        + "\n"
    )
    print("Claude review saved to claude_review.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
