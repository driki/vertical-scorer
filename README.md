# vertical-scorer

**You're building three things. Two of them don't matter yet.**

Every multi-product founder knows this feeling: you have three verticals, five feature requests, two partnership opportunities, and a backlog that could fill a year. Everything feels equally urgent. So you spread yourself across all of it, make incremental progress on everything, and ship nothing.

The math is actually simple. Your live product with paying customers should get 3x the engineering attention of your pilot, and 10x the attention of your idea-stage vertical. But without a system, the shiny new idea wins every time.

**vertical-scorer scores your actions against what actually matters for revenue.** Configure your verticals with their stage and priority. Score every piece of work against them. See a focus report that tells you what to work on and what to defer.

## What it looks like

```
$ vs priorities
  >> payments [live] weight=1.0: ACTIVE: producing revenue, keep feeding
  >> lending [pilot] weight=0.7: PRIORITY: pilot running, needs active attention
     insurance [idea] weight=0.3: BACKLOG: validate before investing

$ vs focus
Focus on payments (live). Defer insurance. Maintain lending.

$ vs score --type feature --detail "new payment checkout flow" --technical 0.8
Business score: 0.82
  Technical: 0.8 x Vertical: 1.0 + Revenue: 1.0
  Verticals: payments
```

That insurance prototype you were about to spend a week on? Business score: 0.26. The checkout optimization you've been avoiding? Score: 0.82. Now you know.

## Quick start

```bash
git clone https://github.com/driki/vertical-scorer.git
cd vertical-scorer

# See priorities (uses demo config)
python cli.py priorities

# Score an action
python cli.py score --type feature --detail "new payment flow" --technical 0.8

# Get a focus report
python cli.py focus
```

## Configure your verticals

Create a YAML file with your product lines:

```yaml
# my-verticals.yaml
verticals:
  - name: marketplace
    stage: live          # idea | building | pilot | live | scaling
    weight: 1.0          # 0.0 to 1.0
    revenue_proximity: 1.0
    keywords:
      - marketplace
      - listing
      - buyer
      - seller
      - transaction

  - name: analytics
    stage: pilot
    weight: 0.7
    revenue_proximity: 0.4
    keywords:
      - analytics
      - dashboard
      - metrics
      - reporting

  - name: api_platform
    stage: idea
    weight: 0.3
    revenue_proximity: 0.1
    keywords:
      - api
      - developer
      - integration
      - webhook
```

```bash
python cli.py --config my-verticals.yaml priorities
```

## Compounding credit

Some work feeds multiple verticals. Infrastructure, shared tooling, platform improvements -- these touch everything. Use `--scope platform` to score them:

```bash
python cli.py score --type infra --detail "improved CI pipeline" \
    --technical 0.6 --scope platform
```

Platform-scope actions get scored against all verticals, weighted by their priorities. Fixing CI that speeds up all three products scores higher than a feature for your lowest-priority vertical.

## How scoring works

```
business_score = technical_score * vertical_weight + revenue_proximity_bonus
```

- **technical_score:** How well did the action succeed? (0-1)
- **vertical_weight:** How important is this vertical right now? (0-1)
- **revenue_proximity:** How close is this vertical to generating revenue? (0-1)
- **platform scope:** Averages across all verticals (compounding credit)

The output tells you what's actually moving the needle vs what feels productive.

## Built for

- **Solo founders** running multiple product experiments
- **Small teams** deciding where to allocate sprint capacity
- **Agencies** juggling multiple client projects at different stages
- **Side-project builders** figuring out which project deserves the weekend

## Python API

```python
from verticalscorer.scorer import Scorer, Vertical

s = Scorer(verticals=[
    Vertical("payments", stage="live", weight=1.0, revenue_proximity=1.0,
             keywords=["payment", "checkout"]),
    Vertical("lending", stage="pilot", weight=0.7, revenue_proximity=0.5,
             keywords=["loan", "credit"]),
])

result = s.score("feature", "checkout-v2",
                 detail="new payment checkout", technical_score=0.8)
# {"business_score": 0.82, "touched_verticals": ["payments"], ...}

priorities = s.priorities()
focus = s.focus_report()
# {"message": "Focus on payments (live). Maintain lending.", ...}
```

## Origin story

I'm building a public data intelligence platform with five verticals (infrastructure leases, municipal financial signals, insurance rate filings, mineral rights, probate records) all powered by the same AI agent pipeline. Without a scoring system, I kept accidentally spending time on idea-stage verticals while the pilot-stage one -- the one closest to revenue -- sat idle. This tool fixed that.

Every action in the pipeline now gets scored against the verticals it touches. Platform work that feeds all five verticals scores higher than a feature for just one. The result: I stopped guessing and started shipping what matters.

## Author

**Matt MacDonald** -- building public record intelligence infrastructure.

[LinkedIn](https://www.linkedin.com/in/mattmacdonald2/) | [GitHub](https://github.com/driki)

## License

MIT
