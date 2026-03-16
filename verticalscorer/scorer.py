"""Score actions against multi-vertical business priorities."""

import json
import sqlite3
from datetime import datetime
from pathlib import Path

import yaml

DEFAULT_DB = Path.home() / ".vertical-scorer" / "scores.db"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS scored_actions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scored_at TEXT NOT NULL,
    action_type TEXT,
    action_key TEXT,
    technical_score REAL,
    business_score REAL,
    touched_verticals TEXT,
    breakdown_json TEXT
);
"""


class Vertical:
    """A product line or business vertical."""

    def __init__(self, name, stage="building", weight=0.5,
                 revenue_proximity=0.3, keywords=None):
        self.name = name
        self.stage = stage
        self.weight = weight
        self.revenue_proximity = revenue_proximity
        self.keywords = [k.lower() for k in (keywords or [])]

    def to_dict(self):
        return {
            "name": self.name, "stage": self.stage, "weight": self.weight,
            "revenue_proximity": self.revenue_proximity, "keywords": self.keywords,
        }

    @classmethod
    def from_dict(cls, d):
        return cls(
            name=d["name"], stage=d.get("stage", "building"),
            weight=d.get("weight", 0.5),
            revenue_proximity=d.get("revenue_proximity", 0.3),
            keywords=d.get("keywords", []),
        )


# Action scope types
SCOPE_TYPES = {
    "platform": "Touches all verticals (infrastructure, shared tooling)",
    "vertical": "Touches specific vertical(s)",
    "overhead": "Necessary but not directly valuable",
}


class Scorer:
    """Score engineering and business actions against vertical priorities."""

    def __init__(self, verticals=None, db_path=None):
        self.verticals = {v.name: v for v in (verticals or [])}
        self.db_path = Path(db_path) if db_path else DEFAULT_DB
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path))
        conn.executescript(_SCHEMA)
        conn.commit()
        conn.close()

    def _conn(self):
        return sqlite3.connect(str(self.db_path))

    @classmethod
    def from_yaml(cls, yaml_path, db_path=None):
        """Load verticals from a YAML config file."""
        with open(yaml_path) as f:
            data = yaml.safe_load(f)
        verticals = [Vertical.from_dict(v) for v in data.get("verticals", [])]
        return cls(verticals=verticals, db_path=db_path)

    @classmethod
    def from_dict(cls, config, db_path=None):
        """Load verticals from a dict."""
        verticals = [Vertical.from_dict(v) for v in config.get("verticals", [])]
        return cls(verticals=verticals, db_path=db_path)

    def add_vertical(self, vertical):
        self.verticals[vertical.name] = vertical

    def detect_verticals(self, context=None, text=""):
        """Detect which verticals an action touches via keyword matching."""
        search = text.lower()
        if context:
            search += " " + " ".join(str(v) for v in context.values()).lower()

        touched = set()
        for name, v in self.verticals.items():
            for kw in v.keywords:
                if kw in search:
                    touched.add(name)
                    break
        return touched

    def score(self, action_type, action_key="", context=None, detail="",
              technical_score=0.0, scope="vertical"):
        """Score an action against business priorities.

        Returns dict with business_score and full breakdown.
        """
        context = context or {}
        touched = self.detect_verticals(context, f"{action_key} {detail}")

        # Compute vertical multiplier
        if scope == "platform":
            touched = set(self.verticals.keys())
            multiplier = sum(v.weight for v in self.verticals.values()) / max(len(self.verticals), 1)
        elif touched:
            multiplier = sum(self.verticals[v].weight for v in touched) / len(touched)
        else:
            multiplier = 0.3  # unknown vertical

        # Revenue proximity
        if touched:
            rev_prox = max(self.verticals[v].revenue_proximity for v in touched)
        else:
            rev_prox = 0.0

        # Combine
        raw = technical_score * multiplier
        if technical_score > 0:
            raw += rev_prox * 0.2

        final = max(-1.0, min(1.0, raw))

        result = {
            "business_score": round(final, 3),
            "technical_score": technical_score,
            "vertical_multiplier": round(multiplier, 3),
            "revenue_proximity": round(rev_prox, 3),
            "scope": scope,
            "touched_verticals": sorted(touched),
        }

        # Store
        conn = self._conn()
        conn.execute(
            "INSERT INTO scored_actions (scored_at, action_type, action_key, "
            "technical_score, business_score, touched_verticals, breakdown_json) "
            "VALUES (?,?,?,?,?,?,?)",
            (datetime.now().isoformat(), action_type, action_key,
             technical_score, final, ",".join(sorted(touched)),
             json.dumps(result)),
        )
        conn.commit()
        conn.close()

        return result

    def priorities(self):
        """Get current vertical priorities with recommendations."""
        result = []
        for name, v in sorted(self.verticals.items(), key=lambda x: x[1].weight, reverse=True):
            stage = v.stage
            if stage == "live" and v.weight >= 0.8:
                rec = "ACTIVE: producing revenue, keep feeding"
            elif stage == "pilot":
                rec = "PRIORITY: pilot running, needs active attention"
            elif stage == "building":
                rec = "IN PROGRESS: build toward pilot"
            elif stage == "scaling":
                rec = "SCALE: optimize and expand"
            elif stage == "idea":
                rec = "BACKLOG: validate before investing"
            else:
                rec = "MONITOR"

            result.append({
                "vertical": name, "stage": stage, "weight": v.weight,
                "revenue_proximity": v.revenue_proximity,
                "recommendation": rec,
            })
        return result

    def focus_report(self):
        """Generate a focus report: what to work on and what to defer."""
        priorities = self.priorities()
        if not priorities:
            return {"focus": [], "defer": [], "message": "No verticals configured."}

        focus = [p for p in priorities if p["weight"] >= 0.7]
        defer = [p for p in priorities if p["weight"] < 0.4]
        middle = [p for p in priorities if 0.4 <= p["weight"] < 0.7]

        top = priorities[0]
        msg = f"Focus on {top['vertical']} ({top['stage']}). "
        if defer:
            msg += f"Defer {', '.join(d['vertical'] for d in defer)}. "
        if middle:
            msg += f"Maintain {', '.join(m['vertical'] for m in middle)}."

        return {"focus": focus, "maintain": middle, "defer": defer, "message": msg}

    def history(self, limit=20):
        """Recent scored actions."""
        conn = self._conn()
        rows = conn.execute(
            "SELECT scored_at, action_type, action_key, technical_score, "
            "business_score, touched_verticals FROM scored_actions "
            "ORDER BY scored_at DESC LIMIT ?", (limit,),
        ).fetchall()
        conn.close()
        return [{"date": r[0][:16], "type": r[1], "key": r[2],
                 "technical": r[3], "business": r[4], "verticals": r[5]}
                for r in rows]
