#!/usr/bin/env python3
"""
OKR Cascade Generator
Creates aligned OKRs from company strategy down to team level.

Features:
- Generates company -> product -> team OKR cascade
- Per-strategy metric defaults so every key result carries its own sane
  numbers (no more "expand to 150,000 new markets")
- Additive vs ratio key results. Additive targets are volumes/flows and are
  partitioned down the cascade by contribution share, reworded as explicit
  contribution commitments. Ratio/score targets are shared by every level
  (an NPS target of 60 does not become 18 at product level).
- Explicit per-strategy team allocation (no brittle keyword matching, no team
  silently dropped from the cascade)
- Alignment scoring across vertical, horizontal, coverage and balance
  dimensions
- Multiple output formats (dashboard, JSON)

Usage:
    python okr_cascade_generator.py growth
    python okr_cascade_generator.py retention --teams "Engineering,Design,Data"
    python okr_cascade_generator.py revenue --contribution 0.4 --json
"""

import json
import re
import argparse
import sys
from typing import Dict, List
from datetime import datetime


# ---------------------------------------------------------------------------
# Strategy definitions
# ---------------------------------------------------------------------------
# Each strategy has 3 objectives and each objective has its OWN key results.
# Every KR declares:
#   template - title template with {metric_key} placeholders
#   current  - metric key for the baseline (None when the KR starts from zero)
#   target   - metric key for the target
#   unit     - measurement unit
#   scale    - 'additive' (volume/flow: partitioned by contribution share) or
#              'ratio' (percentage/score/coefficient: shared at every level)
#   label    - short metric name used to phrase additive contribution KRs
# ---------------------------------------------------------------------------

STRATEGIES: Dict[str, Dict] = {
    'growth': {
        'metrics': {
            'mau_current': 100000, 'mau_target': 150000,
            'mom_growth': 15,
            'new_markets': 3,
            'seg_users': 5000,
            'act_current': 42, 'act_target': 60,
            'use_cases': 3,
            'cac_reduction': 20,
            'viral_current': 0.8, 'viral_target': 1.2,
            'org_current': 25, 'org_target': 40,
        },
        'objectives': [
            {
                'title': 'Accelerate user acquisition and market expansion',
                'key_results': [
                    {'template': 'Increase MAU from {mau_current} to {mau_target}',
                     'current': 'mau_current', 'target': 'mau_target',
                     'unit': 'users', 'scale': 'additive', 'label': 'MAU'},
                    {'template': 'Achieve {mom_growth}% MoM growth rate',
                     'current': None, 'target': 'mom_growth',
                     'unit': '%', 'scale': 'ratio', 'label': 'MoM growth rate'},
                    {'template': 'Expand to {new_markets} new markets',
                     'current': None, 'target': 'new_markets',
                     'unit': 'markets', 'scale': 'ratio', 'label': 'new markets'},
                ],
            },
            {
                'title': 'Achieve product-market fit in new segments',
                'key_results': [
                    {'template': 'Reach {seg_users} users in target segment',
                     'current': None, 'target': 'seg_users',
                     'unit': 'users', 'scale': 'additive', 'label': 'segment users'},
                    {'template': 'Improve activation rate from {act_current}% to {act_target}%',
                     'current': 'act_current', 'target': 'act_target',
                     'unit': '%', 'scale': 'ratio', 'label': 'activation rate'},
                    {'template': 'Validate {use_cases} priority use cases',
                     'current': None, 'target': 'use_cases',
                     'unit': 'use cases', 'scale': 'ratio', 'label': 'priority use cases'},
                ],
            },
            {
                'title': 'Build sustainable growth engine',
                'key_results': [
                    {'template': 'Reduce CAC by {cac_reduction}%',
                     'current': None, 'target': 'cac_reduction',
                     'unit': '%', 'scale': 'ratio', 'label': 'CAC'},
                    {'template': 'Increase viral coefficient from {viral_current} to {viral_target}',
                     'current': 'viral_current', 'target': 'viral_target',
                     'unit': 'coefficient', 'scale': 'ratio', 'label': 'viral coefficient'},
                    {'template': 'Grow organic acquisition share from {org_current}% to {org_target}%',
                     'current': 'org_current', 'target': 'org_target',
                     'unit': '%', 'scale': 'ratio', 'label': 'organic acquisition share'},
                ],
            },
        ],
        'team_allocation': {
            'Growth': [0],
            'Platform': [0, 1, 2],
            'Mobile': [0],
            'Data': [0, 2],
            'Engineering': [0, 1],
            'Design': [1],
            'Product': [0, 1, 2],
        },
    },
    'retention': {
        'metrics': {
            'ret_current': 20, 'ret_target': 35,
            'nps_current': 40, 'nps_target': 60,
            'churn_current': 8, 'churn_target': 5,
            'stick_current': 0.25, 'stick_target': 0.4,
            'csat_current': 7.2, 'csat_target': 8.5,
            'ticket_reduction': 25,
            'ltv_lift': 20,
            'ltvcac_current': 2.5, 'ltvcac_target': 3.5,
            'expansion_lift': 30,
        },
        'objectives': [
            {
                'title': 'Create lasting customer value and loyalty',
                'key_results': [
                    {'template': 'Improve D30 retention from {ret_current}% to {ret_target}%',
                     'current': 'ret_current', 'target': 'ret_target',
                     'unit': '%', 'scale': 'ratio', 'label': 'D30 retention'},
                    {'template': 'Increase NPS from {nps_current} to {nps_target}',
                     'current': 'nps_current', 'target': 'nps_target',
                     'unit': 'points', 'scale': 'ratio', 'label': 'NPS'},
                    {'template': 'Reduce churn from {churn_current}% to below {churn_target}%',
                     'current': 'churn_current', 'target': 'churn_target',
                     'unit': '%', 'scale': 'ratio', 'label': 'churn rate'},
                ],
            },
            {
                'title': 'Deliver a superior user experience',
                'key_results': [
                    {'template': 'Increase DAU/MAU ratio from {stick_current} to {stick_target}',
                     'current': 'stick_current', 'target': 'stick_target',
                     'unit': 'ratio', 'scale': 'ratio', 'label': 'DAU/MAU ratio'},
                    {'template': 'Improve CSAT from {csat_current} to {csat_target}/10',
                     'current': 'csat_current', 'target': 'csat_target',
                     'unit': 'score', 'scale': 'ratio', 'label': 'CSAT'},
                    {'template': 'Reduce support tickets by {ticket_reduction}%',
                     'current': None, 'target': 'ticket_reduction',
                     'unit': '%', 'scale': 'ratio', 'label': 'support ticket volume'},
                ],
            },
            {
                'title': 'Maximize customer lifetime value',
                'key_results': [
                    {'template': 'Increase LTV by {ltv_lift}%',
                     'current': None, 'target': 'ltv_lift',
                     'unit': '%', 'scale': 'ratio', 'label': 'LTV'},
                    {'template': 'Improve LTV/CAC ratio from {ltvcac_current} to {ltvcac_target}',
                     'current': 'ltvcac_current', 'target': 'ltvcac_target',
                     'unit': 'ratio', 'scale': 'ratio', 'label': 'LTV/CAC ratio'},
                    {'template': 'Grow expansion revenue by {expansion_lift}%',
                     'current': None, 'target': 'expansion_lift',
                     'unit': '%', 'scale': 'ratio', 'label': 'expansion revenue'},
                ],
            },
        ],
        'team_allocation': {
            'Growth': [0],
            'Platform': [0, 1, 2],
            'Mobile': [0],
            'Data': [0, 2],
            'Engineering': [1],
            'Design': [1, 2],
            'Product': [0, 1, 2],
        },
    },
    'revenue': {
        'metrics': {
            'arr_current': 10, 'arr_target': 15,
            'rev_growth': 35,
            'gross_margin': 75,
            'arpu_lift': 15,
            't2p_current': 12, 't2p_target': 20,
            'new_tiers': 2,
            'exp_lift': 25,
            'rev_churn': 4,
            'upsell_lift': 20,
        },
        'objectives': [
            {
                'title': 'Drive sustainable revenue growth',
                'key_results': [
                    {'template': 'Grow ARR from ${arr_current}M to ${arr_target}M',
                     'current': 'arr_current', 'target': 'arr_target',
                     'unit': '$M', 'scale': 'additive', 'label': 'ARR'},
                    {'template': 'Achieve {rev_growth}% YoY revenue growth',
                     'current': None, 'target': 'rev_growth',
                     'unit': '%', 'scale': 'ratio', 'label': 'YoY revenue growth'},
                    {'template': 'Maintain {gross_margin}% gross margin',
                     'current': None, 'target': 'gross_margin',
                     'unit': '%', 'scale': 'ratio', 'label': 'gross margin'},
                ],
            },
            {
                'title': 'Optimize monetization strategy',
                'key_results': [
                    {'template': 'Increase ARPU by {arpu_lift}%',
                     'current': None, 'target': 'arpu_lift',
                     'unit': '%', 'scale': 'ratio', 'label': 'ARPU'},
                    {'template': 'Improve trial-to-paid conversion from {t2p_current}% to {t2p_target}%',
                     'current': 't2p_current', 'target': 't2p_target',
                     'unit': '%', 'scale': 'ratio', 'label': 'trial-to-paid conversion'},
                    {'template': 'Launch {new_tiers} new pricing tiers',
                     'current': None, 'target': 'new_tiers',
                     'unit': 'tiers', 'scale': 'ratio', 'label': 'new pricing tiers'},
                ],
            },
            {
                'title': 'Expand revenue per customer',
                'key_results': [
                    {'template': 'Grow expansion revenue by {exp_lift}%',
                     'current': None, 'target': 'exp_lift',
                     'unit': '%', 'scale': 'ratio', 'label': 'expansion revenue'},
                    {'template': 'Reduce revenue churn to {rev_churn}%',
                     'current': None, 'target': 'rev_churn',
                     'unit': '%', 'scale': 'ratio', 'label': 'revenue churn'},
                    {'template': 'Increase upsell rate by {upsell_lift}%',
                     'current': None, 'target': 'upsell_lift',
                     'unit': '%', 'scale': 'ratio', 'label': 'upsell rate'},
                ],
            },
        ],
        'team_allocation': {
            'Growth': [1],
            'Platform': [0, 1, 2],
            'Mobile': [0],
            'Data': [0, 2],
            'Engineering': [1],
            'Design': [2],
            'Product': [0, 1, 2],
        },
    },
    'innovation': {
        'metrics': {
            'breakthrough': 3,
            'new_rev_pct': 20,
            'ttm_reduction': 30,
            'recognitions': 3,
            'awareness_current': 15, 'awareness': 40,
            'parity_reduction': 50,
            'unique_caps': 5,
            'patents': 2,
            'integrations_current': 5, 'integrations': 15,
        },
        'objectives': [
            {
                'title': 'Lead the market through product innovation',
                'key_results': [
                    {'template': 'Launch {breakthrough} breakthrough features',
                     'current': None, 'target': 'breakthrough',
                     'unit': 'features', 'scale': 'ratio', 'label': 'breakthrough features'},
                    {'template': 'Achieve {new_rev_pct}% of revenue from new products',
                     'current': None, 'target': 'new_rev_pct',
                     'unit': '%', 'scale': 'ratio', 'label': 'revenue share from new products'},
                    {'template': 'Reduce time-to-market by {ttm_reduction}%',
                     'current': None, 'target': 'ttm_reduction',
                     'unit': '%', 'scale': 'ratio', 'label': 'time-to-market'},
                ],
            },
            {
                'title': 'Establish market leadership in key capability areas',
                'key_results': [
                    {'template': 'Win {recognitions} analyst or industry recognitions',
                     'current': None, 'target': 'recognitions',
                     'unit': 'recognitions', 'scale': 'ratio', 'label': 'analyst recognitions'},
                    {'template': 'Increase category awareness from {awareness_current}% to {awareness}%',
                     'current': 'awareness_current', 'target': 'awareness',
                     'unit': '%', 'scale': 'ratio', 'label': 'category awareness'},
                    {'template': 'Reduce feature parity gap with category leader by {parity_reduction}%',
                     'current': None, 'target': 'parity_reduction',
                     'unit': '%', 'scale': 'ratio', 'label': 'feature parity gap'},
                ],
            },
            {
                'title': 'Build sustainable competitive differentiation',
                'key_results': [
                    {'template': 'Ship {unique_caps} unique capabilities competitors lack',
                     'current': None, 'target': 'unique_caps',
                     'unit': 'capabilities', 'scale': 'ratio', 'label': 'unique capabilities'},
                    {'template': 'File {patents} patents or IP filings',
                     'current': None, 'target': 'patents',
                     'unit': 'filings', 'scale': 'ratio', 'label': 'patents/IP filings'},
                    {'template': 'Grow integration count from {integrations_current} to {integrations}',
                     'current': 'integrations_current', 'target': 'integrations',
                     'unit': 'integrations', 'scale': 'ratio', 'label': 'third-party integrations'},
                ],
            },
        ],
        'team_allocation': {
            'Growth': [0],
            'Platform': [0, 1, 2],
            'Mobile': [1],
            'Data': [0],
            'Engineering': [0, 1],
            'Design': [1, 2],
            'Product': [0, 1, 2],
        },
    },
    'operational': {
        'metrics': {
            'cycle_current': 10, 'cycle_target': 5,
            'deploy_lift': 40,
            'automation_current': 30, 'automation': 60,
            'users_per_eng_current': 5000, 'users_per_eng': 8000,
            'cost_reduction': 20,
            'uptime': 99.9,
            'incident_reduction': 40,
            'enps_current': 30, 'enps_target': 45,
            'on_time': 95,
        },
        'objectives': [
            {
                'title': 'Improve organizational efficiency',
                'key_results': [
                    {'template': 'Reduce cycle time from {cycle_current} to {cycle_target} days',
                     'current': 'cycle_current', 'target': 'cycle_target',
                     'unit': 'days', 'scale': 'ratio', 'label': 'cycle time'},
                    {'template': 'Increase deployment frequency by {deploy_lift}%',
                     'current': None, 'target': 'deploy_lift',
                     'unit': '%', 'scale': 'ratio', 'label': 'deployment frequency'},
                    {'template': 'Raise automation of manual processes from {automation_current}% to {automation}%',
                     'current': 'automation_current', 'target': 'automation',
                     'unit': '%', 'scale': 'ratio', 'label': 'process automation'},
                ],
            },
            {
                'title': 'Scale operations sustainably',
                'key_results': [
                    {'template': 'Support {users_per_eng} users per engineer (from {users_per_eng_current})',
                     'current': 'users_per_eng_current', 'target': 'users_per_eng',
                     'unit': 'users/engineer', 'scale': 'ratio', 'label': 'users per engineer'},
                    {'template': 'Reduce cost per transaction by {cost_reduction}%',
                     'current': None, 'target': 'cost_reduction',
                     'unit': '%', 'scale': 'ratio', 'label': 'cost per transaction'},
                    {'template': 'Maintain {uptime}% availability',
                     'current': None, 'target': 'uptime',
                     'unit': '%', 'scale': 'ratio', 'label': 'availability'},
                ],
            },
            {
                'title': 'Achieve operational excellence',
                'key_results': [
                    {'template': 'Reduce incidents by {incident_reduction}%',
                     'current': None, 'target': 'incident_reduction',
                     'unit': '%', 'scale': 'ratio', 'label': 'incident count'},
                    {'template': 'Improve team eNPS from {enps_current} to {enps_target}',
                     'current': 'enps_current', 'target': 'enps_target',
                     'unit': 'points', 'scale': 'ratio', 'label': 'team eNPS'},
                    {'template': 'Achieve {on_time}% on-time delivery',
                     'current': None, 'target': 'on_time',
                     'unit': '%', 'scale': 'ratio', 'label': 'on-time delivery'},
                ],
            },
        ],
        'team_allocation': {
            'Growth': [2],
            'Platform': [0, 1, 2],
            'Mobile': [1],
            'Data': [0, 1],
            'Engineering': [0, 2],
            'Design': [2],
            'Product': [0, 1, 2],
        },
    },
}

# Company -> product objective rewording. Exact match on the company title.
PRODUCT_TRANSLATIONS = {
    # growth
    'Accelerate user acquisition and market expansion': 'Build viral product features that drive acquisition',
    'Achieve product-market fit in new segments': 'Validate product hypotheses in target segments',
    'Build sustainable growth engine': 'Create product-led growth loops',
    # retention
    'Create lasting customer value and loyalty': 'Design sticky user experiences',
    'Deliver a superior user experience': 'Deliver a frictionless product experience',
    'Maximize customer lifetime value': 'Create product expansion opportunities',
    # revenue
    'Drive sustainable revenue growth': 'Optimize product monetization',
    'Optimize monetization strategy': 'Build premium product features',
    'Expand revenue per customer': 'Align pricing to product value',
    # innovation
    'Lead the market through product innovation': 'Ship innovative features faster',
    'Establish market leadership in key capability areas': 'Build unique technical capabilities',
    'Build sustainable competitive differentiation': 'Create platform extensibility',
    # operational
    'Improve organizational efficiency': 'Improve product delivery efficiency',
    'Achieve operational excellence': 'Raise product quality and reliability',
    'Scale operations sustainably': 'Scale product operations sustainably',
}

# Company-metric wording -> product-metric wording. Applied only to literal
# text, never inside {placeholders}, and only on word boundaries so "eNPS"
# cannot become "eproduct NPS".
KR_PRODUCT_TERMS = {
    'growth rate': 'feature adoption rate',
    'retention': 'product retention',
    'ARR': 'product-driven revenue',
    'churn': 'product churn',
    'MAU': 'product MAU',
    'NPS': 'product NPS',
}

# Focus phrase appended to team objectives ("... through <focus>").
TEAM_FOCUS = {
    'Growth': 'growth loops',
    'Platform': 'scalable infrastructure',
    'Mobile': 'mobile experience',
    'Data': 'data and insights',
    'Engineering': 'technical delivery',
    'Design': 'user experience',
    'Product': 'product strategy',
}

# Internal render-only keys, stripped from the emitted JSON.
INTERNAL_KEYS = ('template', 'target_key', 'scale', 'label', 'company_target')

_PLACEHOLDER_RE = re.compile(r'(\{[^}]*\})')


def _fmt(value) -> str:
    """Render a metric value for display (12000 -> 12,000, 4.0 -> 4)."""
    if isinstance(value, float) and value.is_integer():
        return f'{int(value):,}'
    if isinstance(value, (int, float)):
        return f'{value:,}'
    return str(value)


class OKRGenerator:
    """Generate and cascade OKRs across the organization."""

    def __init__(self, teams: List[str] = None, product_contribution: float = 0.3):
        """
        Initialize OKR generator.

        Args:
            teams: List of team names (default: Growth, Platform, Mobile, Data)
            product_contribution: Fraction of company KRs that product owns (default: 0.3)
        """
        self.teams = teams or ['Growth', 'Platform', 'Mobile', 'Data']
        self.product_contribution = product_contribution
        # ID prefixes are 3 letters; keep them unique so two teams cannot
        # collapse to the same prefix (e.g. "Product" vs "Production").
        self._team_prefix: Dict[str, str] = {}
        for team in self.teams:
            base = ''.join(c for c in team.upper() if c.isalnum())[:3] or 'TEAM'
            prefix = base
            n = 2
            while prefix in self._team_prefix.values():
                prefix = f'{base}{n}'
                n += 1
            self._team_prefix[team] = prefix

    # ------------------------------------------------------------------
    # Generation
    # ------------------------------------------------------------------
    def generate_company_okrs(self, strategy: str, metrics: Dict) -> Dict:
        """Generate company-level OKRs based on strategy."""

        if strategy not in STRATEGIES:
            strategy = 'growth'

        definition = STRATEGIES[strategy]
        # User-supplied metrics override the strategy defaults.
        filled_metrics = {**definition['metrics'], **(metrics or {})}
        # Remember so lower cascade levels can re-render KR titles.
        self._metrics = filled_metrics

        company_okrs = {
            'level': 'Company',
            'quarter': self._get_current_quarter(),
            'strategy': strategy,
            'objectives': []
        }

        for i, obj_def in enumerate(definition['objectives']):
            obj = {
                'id': f'CO-{i + 1}',
                'title': obj_def['title'],
                'key_results': [],
                'owner': 'CEO',
                'status': 'draft'
            }

            for j, kr_def in enumerate(obj_def['key_results']):
                target = filled_metrics.get(kr_def['target'], 0)
                current = filled_metrics.get(kr_def['current']) if kr_def['current'] else 0
                kr = {
                    'id': f'CO-{i + 1}-KR{j + 1}',
                    'title': self._fill_template(kr_def['template'], filled_metrics),
                    'template': kr_def['template'],
                    'target_key': kr_def['target'],
                    'current': current,
                    'target': target,
                    'unit': kr_def['unit'],
                    'scale': kr_def['scale'],
                    'label': kr_def['label'],
                    'status': 'not_started'
                }
                obj['key_results'].append(kr)

            company_okrs['objectives'].append(obj)

        return company_okrs

    def cascade_to_product(self, company_okrs: Dict) -> Dict:
        """Cascade company OKRs to the product organization."""

        product_okrs = {
            'level': 'Product',
            'quarter': company_okrs['quarter'],
            'parent': 'Company',
            'contribution': self.product_contribution,
            'objectives': []
        }

        for company_obj in company_okrs['objectives']:
            product_obj = {
                'id': f'PO-{company_obj["id"].split("-")[1]}',
                'title': self._translate_to_product(company_obj['title']),
                'parent_objective': company_obj['id'],
                'key_results': [],
                'owner': 'Head of Product',
                'status': 'draft'
            }

            for kr in company_obj['key_results']:
                if kr['scale'] == 'additive':
                    # Volume/flow metric: the product org owns a share of the
                    # movement, phrased as an explicit contribution.
                    target = kr['target'] * self.product_contribution
                    title = self._contribution_title(
                        target, kr['label'], kr['unit'],
                        'company target', kr['target'])
                    basis = 'proportional'
                else:
                    # Ratio/score metric: shared north-star number.
                    target = kr['target']
                    title = self._translate_kr_to_product(
                        self._fill_template(kr['template'],
                                            {**self._metrics,
                                             kr['target_key']: target}))
                    basis = 'shared'

                product_kr = {
                    'id': f'PO-{product_obj["id"].split("-")[1]}-KR{kr["id"].split("KR")[1]}',
                    'title': title,
                    'contributes_to': kr['id'],
                    'current': kr['current'],
                    'target': target,
                    'unit': kr['unit'],
                    'target_basis': basis,
                    'contribution_pct': round(self.product_contribution * 100, 1),
                    # render-only
                    'template': kr['template'],
                    'target_key': kr['target_key'],
                    'scale': kr['scale'],
                    'label': kr['label'],
                    'company_target': kr['target'],
                    'status': 'not_started'
                }
                product_obj['key_results'].append(product_kr)

            product_okrs['objectives'].append(product_obj)

        return product_okrs

    def cascade_to_teams(self, product_okrs: Dict, strategy: str) -> List[Dict]:
        """Cascade product OKRs to individual teams."""

        allocation = STRATEGIES.get(strategy, STRATEGIES['growth'])['team_allocation']
        team_contribution = 1.0 / len(self.teams) if self.teams else 0.25
        team_okrs = []

        for team in self.teams:
            owned = list(allocation.get(team, []))
            if not owned:
                # Unknown team: assign it as supporting the first objective
                # rather than silently dropping it from the cascade.
                owned = [0]
                print(f"Warning: team '{team}' has no predefined focus for the "
                      f"'{strategy}' strategy; assigned to objective 1 as "
                      f"supporting. Edit the generated OKRs to fit reality.",
                      file=sys.stderr)

            team_okr = {
                'level': 'Team',
                'team': team,
                'quarter': product_okrs['quarter'],
                'parent': 'Product',
                'contribution': team_contribution,
                'objectives': []
            }

            for idx in owned:
                if idx >= len(product_okrs['objectives']):
                    continue
                product_obj = product_okrs['objectives'][idx]
                team_obj = {
                    'id': f'{self._team_prefix[team]}-{product_obj["id"].split("-")[1]}',
                    'title': self._translate_to_team(product_obj['title'], team),
                    'parent_objective': product_obj['id'],
                    'key_results': [],
                    'owner': f'{team} PM',
                    'status': 'draft'
                }

                # Team level takes the first two KRs of the parent objective.
                for kr in product_obj['key_results'][:2]:
                    if kr['scale'] == 'additive':
                        target = kr['target'] * team_contribution
                        title = self._contribution_title(
                            target, kr['label'], kr['unit'],
                            'product-level target', kr['target'])
                        basis = 'proportional'
                    else:
                        target = kr['target']
                        title = self._translate_kr_to_team(
                            self._fill_template(kr['template'],
                                                {**self._metrics,
                                                 kr['target_key']: target}), team)
                        basis = 'shared'

                    team_kr = {
                        'id': f'{self._team_prefix[team]}-'
                              f'{team_obj["id"].split("-")[1]}-KR{kr["id"].split("KR")[1]}',
                        'title': title,
                        'contributes_to': kr['id'],
                        'current': kr['current'],
                        'target': target,
                        'unit': kr['unit'],
                        'target_basis': basis,
                        'status': 'not_started'
                    }
                    team_obj['key_results'].append(team_kr)

                team_okr['objectives'].append(team_obj)

            if team_okr['objectives']:
                team_okrs.append(team_okr)

        return team_okrs

    # ------------------------------------------------------------------
    # Dashboard
    # ------------------------------------------------------------------
    def generate_okr_dashboard(self, all_okrs: Dict) -> str:
        """Generate OKR dashboard view."""

        dashboard = ["=" * 60]
        dashboard.append("OKR CASCADE DASHBOARD")
        dashboard.append(f"Quarter: {all_okrs.get('quarter', 'Q1 2025')}")
        dashboard.append(f"Strategy: {all_okrs.get('strategy', 'growth').upper()}")
        dashboard.append(f"Teams: {', '.join(self.teams)}")
        dashboard.append(f"Product Contribution: {self.product_contribution * 100:.0f}%")
        dashboard.append("=" * 60)

        if 'company' in all_okrs:
            dashboard.append("\n🏢 COMPANY OKRS\n")
            for obj in all_okrs['company']['objectives']:
                dashboard.append(f"📌 {obj['id']}: {obj['title']}")
                for kr in obj['key_results']:
                    dashboard.append(f"   └─ {kr['id']}: {kr['title']}")

        if 'product' in all_okrs:
            dashboard.append("\n🚀 PRODUCT OKRS\n")
            for obj in all_okrs['product']['objectives']:
                dashboard.append(f"📌 {obj['id']}: {obj['title']}")
                dashboard.append(f"   ↳ Supports: {obj.get('parent_objective', 'N/A')}")
                for kr in obj['key_results']:
                    dashboard.append(f"   └─ {kr['id']}: {kr['title']}")

        if 'teams' in all_okrs:
            dashboard.append("\n👥 TEAM OKRS\n")
            for team_okr in all_okrs['teams']:
                dashboard.append(f"\n{team_okr['team']} Team:")
                for obj in team_okr['objectives']:
                    dashboard.append(f"  📌 {obj['id']}: {obj['title']}")
                    for kr in obj['key_results']:
                        dashboard.append(f"     └─ {kr['id']}: {kr['title']}")

        dashboard.append("\n\n📊 ALIGNMENT MATRIX\n")
        dashboard.append("Company → Product → Teams")
        dashboard.append("-" * 40)

        if 'company' in all_okrs and 'product' in all_okrs:
            for c_obj in all_okrs['company']['objectives']:
                dashboard.append(f"\n{c_obj['id']}")
                for p_obj in all_okrs['product']['objectives']:
                    if p_obj.get('parent_objective') == c_obj['id']:
                        dashboard.append(f"  ├─ {p_obj['id']}")
                        if 'teams' in all_okrs:
                            for team_okr in all_okrs['teams']:
                                for t_obj in team_okr['objectives']:
                                    if t_obj.get('parent_objective') == p_obj['id']:
                                        dashboard.append(f"    └─ {t_obj['id']} ({team_okr['team']})")

        return "\n".join(dashboard)

    # ------------------------------------------------------------------
    # Alignment scoring
    # ------------------------------------------------------------------
    def calculate_alignment_score(self, all_okrs: Dict) -> Dict:
        """Calculate alignment score across the OKR cascade.

        Interpretation: vertical alignment and coverage are structural by
        construction in this generator (every child carries a parent link and
        every company KR gets a product counterpart), so they read 100% for
        any generated cascade and act as a check on manual edits rather than a
        measure of strategic quality. Horizontal alignment and balance are the
        dimensions that actually discriminate between configurations.
        """
        scores = {
            'vertical_alignment': 0,
            'horizontal_alignment': 0,
            'coverage': 0,
            'balance': 0,
            'overall': 0
        }

        # Vertical alignment: every objective below company level links to a parent.
        total_objectives = 0
        aligned_objectives = 0

        if 'product' in all_okrs:
            for obj in all_okrs['product']['objectives']:
                total_objectives += 1
                if 'parent_objective' in obj:
                    aligned_objectives += 1

        if 'teams' in all_okrs:
            for team in all_okrs['teams']:
                for obj in team['objectives']:
                    total_objectives += 1
                    if 'parent_objective' in obj:
                        aligned_objectives += 1

        if total_objectives > 0:
            scores['vertical_alignment'] = round((aligned_objectives / total_objectives) * 100, 1)

        # Horizontal alignment: share of product objectives jointly owned by
        # two or more teams (cross-team coordination on shared goals).
        if 'teams' in all_okrs and 'product' in all_okrs and len(all_okrs['teams']) > 1:
            owners: Dict[str, set] = {}
            for team in all_okrs['teams']:
                for obj in team['objectives']:
                    parent = obj.get('parent_objective')
                    if parent:
                        owners.setdefault(parent, set()).add(team['team'])

            total_product = len(all_okrs['product']['objectives'])
            if total_product > 0:
                shared = sum(1 for owners_ in owners.values() if len(owners_) >= 2)
                scores['horizontal_alignment'] = round((shared / total_product) * 100, 1)

        # Coverage: share of company KRs with a product counterpart.
        if 'company' in all_okrs and 'product' in all_okrs:
            company_krs = sum(len(obj['key_results']) for obj in all_okrs['company']['objectives'])
            covered_krs = sum(len(obj['key_results']) for obj in all_okrs['product']['objectives'])
            if company_krs > 0:
                scores['coverage'] = round((covered_krs / company_krs) * 100, 1)

        # Balance: evenness of objective distribution across teams.
        if 'teams' in all_okrs:
            objectives_per_team = [len(team['objectives']) for team in all_okrs['teams']]
            if objectives_per_team:
                avg_objectives = sum(objectives_per_team) / len(objectives_per_team)
                variance = sum((x - avg_objectives) ** 2 for x in objectives_per_team) \
                    / len(objectives_per_team)
                scores['balance'] = round(max(0, 100 - variance * 10), 1)

        scores['overall'] = round(sum([
            scores['vertical_alignment'] * 0.4,
            scores['horizontal_alignment'] * 0.2,
            scores['coverage'] * 0.2,
            scores['balance'] * 0.2
        ]), 1)

        return scores

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _get_current_quarter(self) -> str:
        """Get current quarter"""
        now = datetime.now()
        quarter = (now.month - 1) // 3 + 1
        return f"Q{quarter} {now.year}"

    def _fill_template(self, template: str, metrics: Dict) -> str:
        """Fill a KR template with metric values."""
        result = template
        for key, value in metrics.items():
            result = result.replace(f'{{{key}}}', _fmt(value))
        return result

    def _contribution_title(self, target, label: str, unit: str,
                            ref_label: str, ref_value) -> str:
        """Phrase an additive (partitioned) KR as an explicit contribution to
        the parent target, so the number always reads as a share of a larger
        movement rather than a nonsensical level."""
        value = f'${_fmt(target)}M' if unit == '$M' else _fmt(target)
        reference = f'${_fmt(ref_value)}M' if unit == '$M' else _fmt(ref_value)
        return f'Contribute {value} toward {label} ({ref_label}: {reference})'

    def _translate_to_product(self, company_objective: str) -> str:
        """Translate a company objective to a product objective."""
        return PRODUCT_TRANSLATIONS.get(company_objective, f"Product: {company_objective}")

    def _translate_kr_to_product(self, kr: str) -> str:
        """Translate a KR to product context. Placeholders are preserved
        untouched and term replacement is word-bounded so metric names inside
        other words (eNPS, LTV/CAC) are never corrupted."""
        result = kr
        for term, replacement in KR_PRODUCT_TERMS.items():
            pattern = re.compile(rf'\b{re.escape(term)}\b')
            new_result, count = pattern.subn(replacement, result)
            if count:
                return new_result
        return result

    def _translate_to_team(self, objective: str, team: str) -> str:
        """Translate an objective to team context"""
        focus = TEAM_FOCUS.get(team, 'delivery')
        return f"{objective} through {focus}"

    def _translate_kr_to_team(self, kr: str, team: str) -> str:
        """Translate a KR to team context"""
        return f"[{team}] {kr}"


def parse_teams(teams_str: str) -> List[str]:
    """Parse comma-separated team string into list"""
    if not teams_str:
        return None
    return [t.strip() for t in teams_str.split(',') if t.strip()]


def build_summary(all_okrs: Dict) -> Dict:
    """Build a compact summary block for JSON output."""
    company = all_okrs.get('company', {}).get('objectives', [])
    product = all_okrs.get('product', {}).get('objectives', [])
    teams = all_okrs.get('teams', [])
    return {
        'total_objectives': len(company) + len(product)
            + sum(len(t['objectives']) for t in teams),
        'total_key_results': sum(len(o['key_results']) for o in company)
            + sum(len(o['key_results']) for o in product)
            + sum(sum(len(o['key_results']) for o in t['objectives']) for t in teams),
        'company_objectives': len(company),
        'product_objectives': len(product),
        'team_objectives': sum(len(t['objectives']) for t in teams),
        'teams_involved': len(teams),
    }


def strip_internal_keys(node):
    """Remove render-only keys so they never leak into the emitted JSON."""
    if isinstance(node, dict):
        for key in INTERNAL_KEYS:
            node.pop(key, None)
        for value in node.values():
            strip_internal_keys(value)
    elif isinstance(node, list):
        for item in node:
            strip_internal_keys(item)


def main():
    parser = argparse.ArgumentParser(
        description='Generate OKR cascade from company strategy to team level',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate growth strategy OKRs with default teams
  python okr_cascade_generator.py growth

  # Custom teams
  python okr_cascade_generator.py retention --teams "Engineering,Design,Data,Growth"

  # Custom product contribution percentage
  python okr_cascade_generator.py revenue --contribution 0.4

  # JSON output
  python okr_cascade_generator.py innovation --json

  # Override specific metrics (keys are strategy-specific)
  python okr_cascade_generator.py growth --metrics '{"mau_current": 200000, "mau_target": 300000}'

  # All options combined
  python okr_cascade_generator.py operational --teams "Core,Platform" --contribution 0.5 --json
        """
    )

    parser.add_argument(
        'strategy',
        nargs='?',
        choices=list(STRATEGIES.keys()),
        default='growth',
        help='Strategy type (default: growth)'
    )

    parser.add_argument(
        '--teams', '-t',
        type=str,
        help='Comma-separated list of team names (default: Growth,Platform,Mobile,Data)'
    )

    parser.add_argument(
        '--contribution', '-c',
        type=float,
        default=0.3,
        help='Product contribution to company OKRs as decimal (default: 0.3 = 30%%)'
    )

    parser.add_argument(
        '--json', '-j',
        action='store_true',
        help='Output as JSON instead of dashboard'
    )

    parser.add_argument(
        '--metrics', '-m',
        type=str,
        help='Metrics as JSON string; keys override strategy defaults'
    )

    args = parser.parse_args()

    teams = parse_teams(args.teams)

    if args.metrics:
        try:
            user_metrics = json.loads(args.metrics)
        except json.JSONDecodeError as exc:
            print(f"Error: --metrics is not valid JSON: {exc}", file=sys.stderr)
            return 1
        if not isinstance(user_metrics, dict):
            print("Error: --metrics must be a JSON object", file=sys.stderr)
            return 1
    else:
        user_metrics = {}

    if not 0 < args.contribution <= 1:
        print("Error: Contribution must be between 0 and 1 (exclusive of 0)", file=sys.stderr)
        return 1

    generator = OKRGenerator(teams=teams, product_contribution=args.contribution)

    company_okrs = generator.generate_company_okrs(args.strategy, user_metrics)
    product_okrs = generator.cascade_to_product(company_okrs)
    team_okrs = generator.cascade_to_teams(product_okrs, args.strategy)

    all_okrs = {
        'quarter': company_okrs['quarter'],
        'strategy': args.strategy,
        'company': company_okrs,
        'product': product_okrs,
        'teams': team_okrs
    }

    alignment = generator.calculate_alignment_score(all_okrs)

    if args.json:
        all_okrs['alignment_scores'] = alignment
        all_okrs['summary'] = build_summary(all_okrs)
        all_okrs['config'] = {
            'teams': generator.teams,
            'product_contribution': generator.product_contribution
        }
        strip_internal_keys(all_okrs)
        print(json.dumps(all_okrs, indent=2))
    else:
        dashboard = generator.generate_okr_dashboard(all_okrs)
        print(dashboard)

        print("\n\n🎯 ALIGNMENT SCORES")
        print("-" * 40)
        for metric, score in alignment.items():
            status = "✓" if score >= 80 else "!" if score >= 60 else "✗"
            print(f"{status} {metric.replace('_', ' ').title()}: {score}%")

        if alignment['overall'] >= 80:
            print("\n✅ Overall alignment is GOOD (≥80%)")
        elif alignment['overall'] >= 60:
            print("\n⚠️  Overall alignment NEEDS ATTENTION (60-80%)")
        else:
            print("\n❌ Overall alignment is POOR (<60%)")


if __name__ == "__main__":
    sys.exit(main())
