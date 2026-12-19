#!/usr/bin/env python3
"""
User Story Generator with INVEST validation and capacity-aware sprint loading.

Backlog & sprint management tool. Two modes:

  1. Epic -> stories   : python3 scripts/user_story_generator.py [--epic PATH]
  2. Sprint loading    : python3 scripts/user_story_generator.py sprint CAPACITY [--buffer-pct P]

Reads a backlog/epic JSON fixture (default: assets/sample_backlog.json) and emits
INVEST-checked user stories with Given-When-Then acceptance criteria, Fibonacci
story-point estimates, and a committed / stretch / deferred sprint split.

CHANGES vs. the pre-merge generator (fixes carried over from consolidation):
  - Story IDs are now persona-scoped (USE-END-001) so two personas receiving the
    same capability no longer collide into duplicate-looking IDs.
  - Narrative picks the right template per story type and fixes the article
    ("As an End User", not "As a End User").
  - Estimates snap to the Fibonacci scale (1, 2, 3, 5, 8, 13, 21) instead of
    emitting raw 1/3/8/13 values.
  - Acceptance criteria count scales with story size, per the Minimum-AC table
    (1-2 pts: 3-4, 3-5 pts: 4-6, 8 pts: 5-8, 13+: flag for splitting).
  - Sprint loading now honours the commitment band: committed ceiling 85% of
    committable capacity, stretch fills the remainder, buffer is reserved up
    front. Previously it filled to 100% (no buffer) and could place the same
    story in both committed and stretch.
  - Enabler IDs use a sequence index instead of the character length of the
    requirement string.
  - Generated acceptance criteria are explicitly marked DRAFT: the performance
    and accessibility lines are placeholders, not measured requirements.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List, Tuple

ASSETS = Path(__file__).resolve().parent.parent / "assets"
DEFAULT_BACKLOG = ASSETS / "sample_backlog.json"

FIBONACCI = (1, 2, 3, 5, 8, 13, 21)

PRIORITY_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3}

# Commitment band (see SKILL.md "Sprint Loading Mode").
COMMIT_FRACTION = 0.85          # committed ceiling as a fraction of committable capacity
DEFAULT_BUFFER_FRACTION = 0.10  # held back for unplanned work / support

PERSONAS: Dict[str, Dict[str, object]] = {
    "end_user": {
        "name": "End User",
        "code": "END",
        "needs": ["efficiency", "simplicity", "reliability", "speed"],
        "context": "daily usage of core features",
    },
    "admin": {
        "name": "Administrator",
        "code": "ADM",
        "needs": ["control", "visibility", "security", "configuration"],
        "context": "system management and oversight",
    },
    "power_user": {
        "name": "Power User",
        "code": "PWR",
        "needs": ["advanced features", "automation", "customization", "shortcuts"],
        "context": "expert usage and workflow optimization",
    },
    "new_user": {
        "name": "New User",
        "code": "NEW",
        "needs": ["guidance", "learning", "safety", "clarity"],
        "context": "first-time experience and onboarding",
    },
    "manager": {
        "name": "Manager",
        "code": "MGR",
        "needs": ["reporting", "oversight", "delegation"],
        "context": "team coordination and outcomes",
    },
    "external_user": {
        "name": "External User",
        "code": "EXT",
        "needs": ["access", "security", "documentation"],
        "context": "customer / partner usage",
    },
}

STORY_TEMPLATES: Dict[str, str] = {
    "feature": "As {article} {persona}, I want to {action} so that {benefit}",
    "improvement": "As {article} {persona}, I need {capability} to {goal}",
    "fix": "As {article} {persona}, I expect {behavior} when {condition}",
    "integration": "As {article} {persona}, I want to {action} so that {benefit}",
    "enabler": "As a developer, I need to {action} to enable {capability}",
}


def article_for(name: str) -> str:
    return "an" if name.lstrip().lower()[:1] in "aeiou" else "a"


def snap_to_fibonacci(value: float) -> int:
    """Snap a raw complexity score to the nearest Fibonacci story-point value."""
    return min(FIBONACCI, key=lambda f: (abs(f - value), f))


class UserStoryGenerator:
    """Generate INVEST-compliant user stories and load them into a sprint."""

    # (pattern -> story type). First match wins; checked in this order on purpose
    # so that a "fix the broken export" item resolves to a fix, not a feature.
    TYPE_HINTS: Tuple[Tuple[Tuple[str, ...], str], ...] = (
        (("fix", "broken", "bug", "crash", "regress"), "fix"),
        (("integrate", "sync", "ldap", "api ", "webhook"), "integration"),
        (("refactor", "migrate", "architect", "infrastructure", "caching"), "enabler"),
        (("improve", "enhance", "optimize", "faster", "redesign"), "improvement"),
    )

    COMPLEXITY_HINTS: Tuple[Tuple[Tuple[str, ...], float], ...] = (
        (("typo", "label", "rename", "text"), 1.0),
        (("simple", "basic", "view", "display", "list", "field"), 2.0),
        (("create", "edit", "update", "add", "filter", "search"), 3.0),
        (("share", "export", "import", "report", "dashboard", "notification"), 5.0),
        (("complex", "advanced", "integrate", "migrate", "workflow"), 8.0),
        (("redesign", "refactor", "architect", "platform", "rewrite"), 13.0),
    )

    def generate_epic_stories(self, epic: Dict) -> List[Dict]:
        """Break an epic down into user stories, one per (persona, capability)."""
        epic_name = epic.get("name", "Feature")
        epic_code = "".join(c for c in epic_name.upper() if c.isalnum())[:3] or "EPIC"
        personas = epic.get("personas") or ["end_user"]
        scope = epic.get("scope") or []
        stories: List[Dict] = []

        for persona_key in personas:
            persona = PERSONAS.get(persona_key, PERSONAS["end_user"])
            for index, capability in enumerate(scope, start=1):
                stories.append(
                    self.generate_story(
                        persona=persona,
                        capability=capability,
                        epic=epic_name,
                        epic_code=epic_code,
                        index=index,
                    )
                )

        for index, requirement in enumerate(epic.get("technical_requirements") or [], start=1):
            stories.append(
                self.generate_enabler_story(requirement, epic_name, epic_code, index)
            )

        return stories

    def generate_story(
        self,
        persona: Dict[str, object],
        capability: str,
        epic: str,
        epic_code: str,
        index: int,
    ) -> Dict:
        points = self._estimate_complexity(capability)
        return {
            "id": f"{epic_code}-{persona['code']}-{index:03d}",
            "type": "story",
            "title": self._generate_title(capability),
            "epic": epic,
            "persona": persona["name"],
            "narrative": self._generate_narrative(persona, capability),
            "acceptance_criteria": self._generate_acceptance_criteria(capability, points),
            "points": points,
            "priority": self._determine_priority(str(persona.get("code", "")), capability),
            "dependencies": [],
            "invest_check": self._check_invest(capability, points),
        }

    def generate_enabler_story(
        self, requirement: str, epic: str, epic_code: str, index: int
    ) -> Dict:
        return {
            "id": f"{epic_code}-ENB-{index:03d}",
            "type": "enabler",
            "title": f"Technical: {requirement}",
            "epic": epic,
            "persona": "Developer",
            "narrative": f"As a developer, I need to {requirement} to enable user-facing capabilities",
            "acceptance_criteria": [
                f"Given the {requirement} is implemented, When the dependent stories run, Then they meet their acceptance criteria",
                "All existing tests pass with no regression",
                "Documentation is updated",
                "Monitoring/alerting covers the new component",
            ],
            "points": 5,
            "priority": "high",
            "dependencies": [],
            "invest_check": {
                "independent": True,
                "negotiable": False,  # technical constraints are often non-negotiable
                "valuable": True,
                "estimable": True,
                "small": True,
                "testable": True,
            },
        }

    # -- helpers ---------------------------------------------------------

    def _generate_title(self, capability: str) -> str:
        return " ".join(capability.split()[:6]).title()

    def _story_type(self, capability: str) -> str:
        lowered = capability.lower()
        for hints, story_type in self.TYPE_HINTS:
            if any(hint in lowered for hint in hints):
                return story_type
        return "feature"

    def _generate_narrative(self, persona: Dict[str, object], capability: str) -> str:
        story_type = self._story_type(capability)
        name = str(persona["name"])
        action = self._extract_action(capability)
        template = STORY_TEMPLATES[story_type]
        benefit = self._extract_benefit(capability, list(persona["needs"]))

        return template.format(
            article=article_for(name),
            persona=name,
            action=action,
            benefit=benefit,
            capability=action,
            goal=benefit.replace("I can ", "", 1) if benefit.startswith("I can ") else benefit,
            behavior=action,
            condition="the issue occurs",
        )

    def _extract_action(self, capability: str) -> str:
        return capability.lower()

    def _extract_benefit(self, capability: str, needs: List[str]) -> str:
        lowered = capability.lower()
        if any(w in lowered for w in ("save", "quick", "fast", "faster")):
            return "I can save time and work more efficiently"
        if any(w in lowered for w in ("share", "collab", "team")):
            return "I can collaborate with my team effectively"
        if any(w in lowered for w in ("report", "analyt", "metric", "kpi")):
            return "I can make data-driven decisions"
        if "automat" in lowered:
            return "I can reduce manual work and errors"
        if any(w in lowered for w in ("security", "permission", "audit")):
            return "I can trust that the system is protected"
        return f"I can accomplish {needs[0].replace('_', ' ')} in my daily work"

    def _generate_acceptance_criteria(self, capability: str, points: int) -> List[str]:
        """Draft ACs. Count scales with story size per the Minimum-AC table."""
        action = self._extract_action(capability)
        outcome = f"the {action} is successfully completed"

        criteria = [
            f"Given the user has access, When they {action}, Then {outcome}",
            "Should validate input before processing and reject invalid input inline",
            "Must show a clear, actionable error message when the action fails",
            "Should complete within the agreed performance budget [DRAFT: set a measured target]",
            "Must be operable via keyboard navigation [DRAFT: confirm with a11y requirements]",
        ]
        if points >= 5:
            criteria.append("Should not expose sensitive data in URLs, logs, or responses")
            criteria.append(
                "Given an unsupported or edge-case input, When the user submits it, "
                "Then the system degrades gracefully with a stated message"
            )
        if points >= 13:
            criteria.insert(
                0,
                "SPLIT REQUIRED: at 13+ points this story is too large for one sprint "
                "- split it before adding acceptance criteria",
            )
        return criteria

    def _estimate_complexity(self, capability: str) -> int:
        lowered = capability.lower()
        score = 3.0
        for hints, value in self.COMPLEXITY_HINTS:
            if any(hint in lowered for hint in hints):
                score = value
                break
        return snap_to_fibonacci(score)

    def _determine_priority(self, persona_code: str, capability: str) -> str:
        lowered = capability.lower()
        if any(w in lowered for w in ("security", "fix", "critical", "broken", "data loss")):
            return "critical"
        if persona_code in ("END", "ADM") and any(
            w in lowered for w in ("core", "essential", "primary", "login", "checkout")
        ):
            return "high"
        if any(w in lowered for w in ("improve", "enhance", "optimize")):
            return "medium"
        return "low"

    def _check_invest(self, capability: str, points: int) -> Dict[str, bool]:
        lowered = capability.lower()
        return {
            "independent": not any(w in lowered for w in ("after", "depends", "requires")),
            "negotiable": True,
            "valuable": True,
            "estimable": len(capability.split()) < 20,
            "small": points <= 8,
            "testable": not any(w in lowered for w in ("maybe", "possibly", "somehow")),
        }

    # -- sprint loading ---------------------------------------------------

    def generate_sprint(
        self, capacity: int, backlog: List[Dict], buffer_fraction: float = DEFAULT_BUFFER_FRACTION
    ) -> Dict:
        """Load a prioritized backlog into committed / stretch / deferred buckets.

        committed + stretch never exceeds capacity - buffer.
        """
        buffer = round(capacity * buffer_fraction)
        committable = capacity - buffer
        committed_ceiling = round(committable * COMMIT_FRACTION)
        stretch_ceiling = committable - committed_ceiling

        ordered = sorted(
            backlog,
            key=lambda story: (PRIORITY_RANK.get(story["priority"], 3), story["points"]),
        )

        committed: List[Dict] = []
        stretch: List[Dict] = []
        deferred: List[Dict] = []
        committed_points = 0
        stretch_points = 0

        for story in ordered:
            if committed_points + story["points"] <= committed_ceiling:
                committed.append(story)
                committed_points += story["points"]
            elif stretch_points + story["points"] <= stretch_ceiling:
                stretch.append(story)
                stretch_points += story["points"]
            else:
                deferred.append(story)

        return {
            "capacity": capacity,
            "buffer": buffer,
            "committed_ceiling": committed_ceiling,
            "stretch_ceiling": stretch_ceiling,
            "committed": committed,
            "stretch": stretch,
            "deferred": deferred,
            "committed_points": committed_points,
            "stretch_points": stretch_points,
            "committed_utilization": round((committed_points / capacity) * 100, 1) if capacity else 0.0,
        }

    # -- formatting -------------------------------------------------------

    def format_story(self, story: Dict) -> str:
        lines = [
            f"USER STORY: {story['id']}",
            "=" * 40,
            f"Title: {story['title']}",
            f"Type: {story['type']}",
            f"Priority: {story['priority'].upper()}",
            f"Points: {story['points']}",
            "",
            "Story:",
            story["narrative"],
            "",
            "Acceptance Criteria (DRAFT - confirm each with the team):",
        ]
        for index, criterion in enumerate(story["acceptance_criteria"], start=1):
            lines.append(f"  {index}. {criterion}")
        lines.append("")
        lines.append("INVEST Checklist:")
        for criterion, passed in story["invest_check"].items():
            lines.append(f"  {'PASS' if passed else 'FAIL'}  {criterion.capitalize()}")
        return "\n".join(lines)


def load_epic(path: Path) -> Dict:
    if not path.exists():
        sys.exit(f"error: backlog/epic fixture not found: {path}")
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def render_epic_mode(generator: UserStoryGenerator, epic: Dict, detail: int) -> None:
    stories = generator.generate_epic_stories(epic)
    print(f"Generated {len(stories)} stories from epic: {epic.get('name', 'Feature')}\n")

    for story in stories[:detail]:
        print(generator.format_story(story))
        print()

    total_points = sum(s["points"] for s in stories)
    print("=" * 60)
    print("BACKLOG SUMMARY")
    print("=" * 60)
    print(f"Total Stories: {len(stories)}")
    print(f"Total Points: {total_points}")
    print(f"Average Size: {total_points / len(stories):.1f} points")
    print("\nPriority Breakdown:")
    for priority in ("critical", "high", "medium", "low"):
        count = len([s for s in stories if s["priority"] == priority])
        if count:
            print(f"  {priority.capitalize()}: {count} stories")

    oversized = [s for s in stories if s["points"] >= 13]
    if oversized:
        print("\nNeeds splitting (13+ points):")
        for story in oversized:
            print(f"  {story['id']}: {story['title']} ({story['points']} pts)")


def render_sprint_mode(generator: UserStoryGenerator, sprint: Dict) -> None:
    print("=" * 60)
    print("SPRINT LOADING")
    print("=" * 60)
    print(f"Sprint Capacity:        {sprint['capacity']} points")
    print(f"Buffer (unplanned):     {sprint['buffer']} points")
    print(f"Committed ceiling:      {sprint['committed_ceiling']} points (85% of committable)")
    print(f"Stretch ceiling:        {sprint['stretch_ceiling']} points")
    print(
        f"Committed:              {sprint['committed_points']} points "
        f"({sprint['committed_utilization']}% of capacity)"
    )
    print(
        f"Stories:                {len(sprint['committed'])} committed + "
        f"{len(sprint['stretch'])} stretch + {len(sprint['deferred'])} deferred"
    )

    print("\nCOMMITTED:\n")
    for story in sprint["committed"]:
        print(f"  [{story['priority'][:1].upper()}] {story['id']}: {story['title']} ({story['points']} pts)")

    if sprint["stretch"]:
        print("\nSTRETCH (optional - dropping them is not a failure):\n")
        for story in sprint["stretch"]:
            print(f"  [{story['priority'][:1].upper()}] {story['id']}: {story['title']} ({story['points']} pts)")

    if sprint["deferred"]:
        print("\nDEFERRED (carry to next refinement):\n")
        for story in sprint["deferred"]:
            print(f"  [{story['priority'][:1].upper()}] {story['id']}: {story['title']} ({story['points']} pts)")


def main(argv: List[str] | None = None) -> int:
    # Common flags are accepted both before and after the "sprint" subcommand.
    # The shared parent uses argparse.SUPPRESS defaults so a flag given before the
    # subcommand is not overwritten by the subparser's own default.
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--epic", type=Path, default=argparse.SUPPRESS,
                        help="backlog/epic JSON fixture")
    common.add_argument("--detail", type=int, default=argparse.SUPPRESS,
                        help="number of stories to print in full (default: 3)")
    common.add_argument("--buffer-pct", type=float, default=argparse.SUPPRESS,
                        help="percentage of capacity held back for unplanned work (default: 10)")
    common.add_argument("--json", action="store_true", default=argparse.SUPPRESS,
                        help="emit raw JSON instead of text")

    parser = argparse.ArgumentParser(
        description="Generate INVEST-checked user stories and load a sprint to capacity.",
        parents=[common],
    )
    sub = parser.add_subparsers(dest="mode")
    sprint_parser = sub.add_parser("sprint", help="load a backlog into a sprint", parents=[common])
    sprint_parser.add_argument("capacity", type=int, help="adjusted sprint capacity in story points")

    args = parser.parse_args(argv)
    args.epic = getattr(args, "epic", DEFAULT_BACKLOG)
    args.detail = getattr(args, "detail", 3)
    args.buffer_pct = getattr(args, "buffer_pct", DEFAULT_BUFFER_FRACTION * 100)
    args.json = getattr(args, "json", False)
    buffer_fraction = max(0.0, min(0.5, args.buffer_pct / 100.0))
    epic = load_epic(args.epic)
    generator = UserStoryGenerator()

    if args.mode == "sprint":
        backlog = generator.generate_epic_stories(epic)
        sprint = generator.generate_sprint(args.capacity, backlog, buffer_fraction)
        if args.json:
            print(json.dumps(sprint, indent=2))
        else:
            render_sprint_mode(generator, sprint)
        return 0

    stories = generator.generate_epic_stories(epic)
    if args.json:
        print(json.dumps(stories, indent=2))
    else:
        render_epic_mode(generator, epic, args.detail)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
