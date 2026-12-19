# The logic of the system prompt

The fine-tuned model is always run with a short system prompt (about 950 tokens) that matches the one it was trained on. It should be run with that same prompt; I did not test other prompts. The prompt has four parts: the output format, the allowed values, the topic key, and the rules for choosing a primary topic. The full allowed-value lists are in the README; this page shows the parts that carry the judgement.

## Output format (shortened)
One JSON object and nothing else, with 17 keys in a fixed order: `tone, meant, review_type, not_recommend, language, meaning, primary, secondary, priority, controllability, status, host_handling, watch, primary_quote, secondary_quote, handling_quote, also_mentioned`.
Every value comes from a closed list (25 primary topics plus `none`, 14 effects on the guest, 16 watch categories and so on), except `meaning` (one short sentence) and the three quotes.

primary_quote, secondary_quote, handling_quote: exact excerpts copied from the review, or "none". also_mentioned: list of other topics, written TOPIC or TOPIC:Watch category.

secondary is how the primary issue affected the guest (the effect on them), only if the guest says or shows it. Praise and opinion reviews have primary, secondary, priority, controllability, status, host_handling and watch set to "none".

## Topic key (verbatim)
This was added in version 2 to help the thin topics. It gives one short definition for the topics that are easiest to confuse.

> Topic key: HEALTH-HAZARD mold or mildew as the issue (a definite mention, not a guess). LOW-QUALITY host-supplied items that are cheap, worn or have holes. COMFORT beds and furniture as experienced. SUPPLIES towels, linen, toiletries, stock. KITCHEN missing kitchen equipment. NOISE-IN noise from inside the unit or house; NOISE-OUT noise from neighbours, traffic, trains, bars. HOUSE-RULES rules and chores the host imposes, crowding in a shared house. ACCESS keys, codes, check-in and check-out. PRIVACY-SAFETY feeling unsafe or lacking privacy because of the property. AREA safety of the neighbourhood. COMMS host behaviour: no reply, rude, dismissive. ACCURACY listing does not match reality. EXPERIENCE overall experience and value for money. REFUND a money dispute with no underlying fault. OTHER none of these.

## Rules for the primary topic (verbatim)
Reviews often name two or three problems. These rules decide which one leads, and they are the reason version 2 is better than version 1: version 1 picked whichever problem the guest named first.

> Primary with several problems: safety first (if several: the one the guest stresses most, else mold, then pests, then heating failure); a fee, charge or deposit dispute with no underlying fault is REFUND (if a fault started it, the fault leads and money is the secondary, unless the host refused the refund outright and that is the larger grievance); skip anything the guest brushes off; a problem inside the unit that the host can fix beats an outside one (noise from outside, parking, area, building) even if named first; then the one that most affects daily use. A brushed-off watch item (a sewage smell) stays on the record with its watch category. If the guest is unsure it is mold ("weird mildew", "looks like mold"), treat it as a guess: no HEALTH-HAZARD, other rules decide. A structural job (soft floors, stairs, remodelling) does not outrank a quick fix; pests, mold and health or safety stay first. When one fault set off a chain (a broken item, then a refund fight), the underlying fault is the primary and the cost to the guest is the secondary. A trivial hiccup solved at once in a positive review is praise, but a real problem the host or the guest fixed still counts. Host-imposed chores and rules are HOUSE-RULES; a missing socket is TECH.

## How to read the rules
1. **Safety and habitability first.** Mold, pests and heating failure outrank everything. If several, the one the guest stresses most.
2. **Money disputes.** With no underlying fault it is a refund topic. With a fault behind it, the fault leads and money is the effect on the guest.
3. **Skip what the guest brushes off,** but keep a brushed-off safety-type item on the record with its watch category.
4. **Fixable inside beats outside.** The host can fix a broken heater, not the train line, so the heater leads.
5. **Quick fix beats structural,** unless the structural problem is the only real one.
6. **A chain gets its root cause.** A broken item that turned into a refund fight is tagged as the broken item, with money as the effect.
7. **Praise stays praise.** A trivial hiccup solved at once in a happy review does not become an issue.

Each rule was added after a pattern of misses, and each has a reference example in the labelling guide, which is not published.
