# Template for ARCHITECTURE.md

Keep it under about three pages and omit sections that do not apply. Every statement should help someone decide where code goes or why. Delete these hints.

    # <App> architecture

    Last reviewed: YYYY-MM-DD

    ## What this is
    Two sentences: the app, its users, and the architecture in one phrase.

    ## Needs that shaped it
    | Need | Target | Source: stated / assumed |

    ## Overview
    A Mermaid `flowchart` of users, deployable parts, datastores and outside
    systems. Label arrows with what passes along them. At most ~10 boxes.

    ## Code layout
    Folder tree, with one line per folder: what belongs and what does not.

    ## Rules
    Numbered dependency rules, each checkable by a person or a tool.

    ## One request, end to end
    A Mermaid `sequenceDiagram` of the most important action, including a failure.

    ## Data
    Main entities, owning module, and what must change together.

    ## Cross-cutting
    Access, errors, logging, configuration, personal data: one or two lines each.

    ## Running it
    Environments, deployment, backup, rough cost if known.

    ## Testing
    What is tested at which level.

    ## Not doing yet
    | Left out | Add when |

    ## Decisions
    Links to the ADRs.
