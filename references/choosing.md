# Choosing an architecture

Structure is a cost paid today to make particular changes cheap later. Name the change it makes cheap, or leave it out.

## Code structure

| Style | Fits when | Poor fit when | Main cost |
|---|---|---|---|
| Framework defaults (Rails, Django, Laravel, Next.js) | Mostly forms, lists and CRUD; small team; early product | Complex rules shared by several entry points | Rules drift into controllers and models |
| Feature folders (vertical slices) | Many fairly independent features | Features share deep rules | Some duplication |
| Layered (interface, service, data) | Moderate rules, team wants familiarity | Features cut across every layer constantly | Each change touches many files |
| Clean / hexagonal (ports and adapters) | Rich rules that must outlive frameworks or be tested without them; several external systems | CRUD, prototypes, scripts | Mapping code and indirection |
| Modular monolith | Several business areas or teams, one deployable | One small area | Boundaries need enforcement |
| Microservices | Independent teams, or parts with proven different scaling, release or isolation needs | One team, unclear boundaries | Network failure, distributed data, operations |
| Event-driven | Many reactions to one fact, work that can finish later | Users need an immediate consistent answer | Ordering, retries, harder debugging |
| Serverless functions | Spiky or rare work, little operations capacity | Long jobs, steady heavy load | Vendor coupling, cold starts |

Styles combine. A common strong default for a growing product is a modular monolith by feature, with clean boundaries only inside the modules that hold real rules.

## Starting points by app

These are first guesses to test against the user's answers.

| App | Start with | Watch for |
|---|---|---|
| Landing page, blog, portfolio | Static or framework defaults | Adding a backend with no need |
| Internal tool, admin, dashboard | Framework defaults + SQL | Permissions, slow reports |
| SaaS | Modular monolith + PostgreSQL | Tenant isolation in every query |
| Shop, booking, payments | Modular monolith, clean core for orders and money | Idempotency, overselling, audit trail |
| Chat, collaboration | Monolith + WebSocket gateway | Reconnection, ordering, presence |
| Mobile app | Feature folders + thin backend | Offline sync conflicts, old app versions |
| AI or LLM app | Monolith + job queue, model behind an adapter | Cost limits, timeouts, prompt injection, evaluation |
| Data pipeline | Staged batch jobs | Safe re-runs, late data |
| Game | Engine conventions, simulation apart from rendering | Forcing web layering onto it |
| CLI or library | Small core + thin interface | Public API stability |

## Clean architecture, the useful minimum

- **Domain**: rules and their data. Imports no framework, database or network code.
- **Application**: use cases. Coordinates the domain and declares the ports it needs.
- **Adapters**: web handlers, database, outside services. Implement the ports.
- **Composition root**: the one place that wires them together.

Imports point inward only. Test: could the main rules be tested with no database or web server running?

Not required: an interface for every class, a separate model per layer, a repository per table, four folders for a feature with no rules.

## System pieces and what justifies them

| Piece | Add when | Not enough reason |
|---|---|---|
| Relational database | Default for business data | — |
| Document store | Data is read and written whole, with varying shape | "Flexible schema" |
| Cache | A measured slow read, and staleness is acceptable | "For performance" |
| Queue | Work is slow, must survive failure, or arrives in bursts | "To decouple" |
| Search engine | Database full-text search proved insufficient | "We have search" |
| Read replica | Measured read pressure | "To scale" |
| API gateway | Several public services | One backend |
| Kubernetes | A team to run it, and many services | "Production-ready" |

## Always settle

- **Who may do what**: where sign-in and permission checks happen; deny by default.
- **Data ownership**: which module owns each record; which changes must succeed together.
- **Failure**: timeouts everywhere, retries only on repeatable operations, idempotency keys for money.
- **Change**: how schema migrations deploy and roll back.
- **Seeing problems**: structured logs, error reporting, a health check.
- **Recovery**: how much data may be lost, how long downtime may last, and a restore that was tested.
- **Personal data**: what is kept, why, for how long.
