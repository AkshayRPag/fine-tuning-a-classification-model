# Teaching a small open model to read and tag guest reviews

*The goal was a dataset for a dashboard that gives Airbnb hosts actionable insights. That meant understanding what guests write in their reviews and tagging every one of them the same way.*

> **Data credit.** All listing and review data comes from **[Inside Airbnb](https://insideairbnb.com/)** (Chicago, snapshot of 2026-09-19). Inside Airbnb is an independent project that is not affiliated with Airbnb; please read its [data policies](https://insideairbnb.com/data-policies/) before you reuse the data. This repo does not redistribute any of it.
>
> **What is and is not published.** No model weights, no training data, no labelled reviews and no real review text are published here. The examples below are invented. You get the analysis, the method, the prompt logic, the results and the code, so you can repeat the work on your own data.
>
> Independent project. Not affiliated with Airbnb, Inside Airbnb, Meta or Anthropic. Built with Meta Llama 3.1.

## 1. Helping hosts improve their ratings: where to start

To see where help would matter most, I first looked at who the hosts are. I used the Inside Airbnb listings file for Chicago (8,695 listings) and grouped hosts by how many listings they run. It gave me one simple fact about portfolio sizes:

![Six percent of hosts run a quarter of the city](charts/01_hosts_vs_listings.svg)

**72% of hosts run a single listing, but 7% of hosts (the 254 who run six or more) run 46% of all listings.** Most of that group are hosts with **6 to 20 listings**: 217 hosts (6% of all hosts) who run a quarter of the city's listings. The other 37 hosts run 21 or more.

### My hypothesis

Hosts with 6 to 20 listings are the ones struggling most with their ratings. Running that many properties is a lot for a family or an individual, and many of them probably rely on agents or helpers, so quality is harder to keep across multiple properties.

### What the data points to

The listings data does not prove this, but it points the same way:

1. **They run a big slice of the affordable stock.** 76% of the listings of 6-20 hosts are priced under $300, the highest share of any group (69% for single-listing hosts, 73% for 2-5, 53% for 21+). Among all 5,160 listings under $300, they supply 29.6%, level with single-listing hosts (30.9%), and they supply 41% of listings under $100. Their median price ($175) is the lowest of any group.

![The cheapest listings belong to mid-size hosts](charts/02_price_mix_by_host_group.svg)

2. **A large share of the recent guest feedback in this price range is about them.** Listings run by 6-20 hosts priced under $300 are 1,526 listings with 103,835 reviews, and 33,167 of those were written in the last 12 months.

| Price band | Listings | Reviews, lifetime | Reviews, last 12 months | Their share of all recent reviews in the band |
|---|---|---|---|---|
| under $100 | 486 | 27,534 | 6,104 | 55.3% |
| $100-199 | 692 | 50,232 | 17,996 | 36.4% |
| $200-299 | 348 | 26,069 | 9,067 | 25.3% |
| $300+ (for comparison) | 488 | 29,847 | 8,130 | 20.6% |

Across all prices, their listings are 25% of the city but drew **30% of the reviews written in the last 12 months**, 19 reviews per listing per year, the most of any group.

3. **They have the lowest guest ratings.** Hosts with 6-20 listings average **4.71** overall, against other portfolio sizes. A 4.7 is a great rating on Airbnb, so this is not a story about bad hosts. It was a way to dig further into the issue and see where the small gaps are.

![Mid-size hosts get the lowest guest ratings](charts/03_rating_by_host_group.svg)

4. **Few of them look like companies.** A rough check of host names for business words (LLC, Properties, Management and so on) flags 5% of 6-20 hosts, against 11% of 21+ hosts and 1% of single-listing hosts. That fits small personal operators, but a name check is weak evidence.

### Building a labelled dataset

I built the review dataset from the north-side listings of exactly these hosts under $200: **15,191 reviews of 323 listings run by 67 hosts**, matched to the listings file by listing id. That is 27% of the 1,178 under-$200 listings run by 6-20 hosts.

A star rating cannot say what is going wrong, so I used the review text to understand the complaints. I wanted to build a labelled dataset from these reviews and aimed at developing a repeatable process.

## 2. The tagging process

### Designing the tags around a decision

A dataset is only useful if someone can act on what it says. The person I designed it for is an admin who supports hosts, and the decision in front of them is: *which listing needs help first, with what, and can the host fix it?* I used a human-centred approach: start from that person and that decision, then work backwards to the tags.

- **Each tag answers a question the admin would ask.** What went wrong (`primary`), how it affected the guest (`secondary`), how serious it is (`priority`), whether the host can fix it (`controllability`), whether it was resolved (`status`), how the host reacted (`host_handling`), and what to keep watching across reviews (`watch`).
- **"Can the host fix it?" decides which problem leads.** A train line is not something a host can change; a broken water heater is. When a review names several problems, the main one is the one that most affects the guest and that the host can fix. That one idea shaped most of the labelling guide.
- **The effect on the guest is recorded only when the guest says or shows it,** so the dataset never guesses at feelings.
- **Every tag is backed by an exact quote,** so the admin can check the evidence instead of trusting a label.

I did not settle this on paper. Each round of real reviews showed where a tag did not help the decision, and I changed the rules.

### What each review is tagged with

Every review gets one JSON object with 17 fields. The ones that matter most:

| Field | What it holds |
|---|---|
| `primary` | the main cause, from 25 topics (CLEAN, REPAIR, WATER, TECH, NOISE-IN, NOISE-OUT, PESTS, ACCESS, COMMS, REFUND and so on) or `none` for praise |
| `secondary` | how it affected the guest (SLEEP, HEALTH, MONEY, LEFT-EARLY, STRESS, DISCOMFORT ...) |
| `priority`, `controllability`, `status` | how serious, whether the host can fix it, whether it was resolved |
| `host_handling` | attended, responsive, ignored or misled |
| `watch` | one of 16 categories a host should keep an eye on (Mold & mildew, No hot water, Stairwell, Bed comfort ...) |
| `*_quote` | exact excerpts from the review that justify the tags |

### How the labelling process worked

1. **Agents tagged each set.** I wrote a labelling guide, and two blind Claude Sonnet agents tagged sets of 30 reviews each, without seeing each other's tags.
2. **I reviewed every set.** Where the agents disagreed I read the review myself and decided the tag.
3. **Edge cases became rules.** When a review did not fit, such as two problems at once, a problem the guest shrugs off, a money dispute or a guess at mold, I asked what the admin would want to see. I wrote the answer into the guide as a rule with one reference example, then checked the earlier sets against it. The guide went through ten revisions. After a rule changed, I re-tagged the affected reviews and compared them with the old tags to see exactly what moved.
4. **A single agent for later sets.** Once the guide was stable, later sets used one agent, and I reviewed those too.
5. **Masking.** Names, addresses and listing names are masked before anything leaves the machine (`code/mask_example.py` shows the idea).

### Edge cases, one example each

The hard part was not the easy reviews. It was reviews with two problems, or a problem the guest shrugs off. Each rule below came from a miss, and each is in the model's prompt. The examples are invented.

| Edge case | Invented example | Tag | The rule |
|---|---|---|---|
| Two problems, one fixable inside | "Bars were loud until 2am and the Wi-Fi never worked." | primary `TECH`, `NOISE-OUT` in `also_mentioned` | A problem inside the unit that the host can fix beats an outside one, even if it is named second. |
| Safety first | "Parking was impossible, and there was black mold on the bathroom ceiling." | primary `HEALTH-HAZARD` | Safety and habitability come first. |
| A guess is not a finding | "A weird mildew smell in the bathroom, maybe mold?" | no `HEALTH-HAZARD`, other rules decide | If the guest is unsure it is mold, it is treated as a guess. |
| Money dispute, no fault | "They kept $150 of my deposit for no reason and ignored my emails." | primary `REFUND` | A charge or deposit dispute with no underlying fault is REFUND. |
| Money dispute caused by a fault | "The oven broke, I asked for a partial refund and the host agreed." | primary `REPAIR`, secondary `MONEY`, `REFUND` in `also_mentioned` | If a fault started it, the fault leads and money is the effect. |
| Quick fix vs structural | "The stairs were steep and creaky, and there were no towels." | primary `SUPPLIES`, `BUILDING:Stairwell` in `also_mentioned` | A routine fix leads. Structural problems only lead when they are the only real one. |
| A chore is a rule | "We had to strip the beds and take out the trash before checkout." | primary `HOUSE-RULES` | Host-imposed chores are house rules, not cleanliness. |
| A hiccup in a happy review | "Spotless, comfy bed, great host. The key box was stiff at first but the host sent a photo and it was fine." | `none` (praise) | A trivial hiccup solved at once in a positive review is praise. |

### Two worked examples (invented text, real schema)

**Review A:** *"Great location, but the L train runs right behind the building and you hear every one. The bigger problem was that there was no hot water in the shower for two mornings. I messaged the host twice and never got a reply, so we just took cold showers."*

```json
{"tone":"mixed","meant":"negative","review_type":"complaint","not_recommend":false,"language":"en",
 "meaning":"No hot water for two mornings and no reply from the host, with train noise from outside as a lesser issue",
 "primary":"WATER","secondary":"DISCOMFORT","priority":"High","controllability":"manageable","status":"unresolved",
 "host_handling":"ignored","watch":"No hot water / no water",
 "primary_quote":"no hot water in the shower for two mornings","secondary_quote":"took cold showers",
 "handling_quote":"messaged the host twice and never got a reply","also_mentioned":["NOISE-OUT"]}
```
Train noise is named first, but the broken water heater is inside the unit and the host can fix it, so it leads.

**Review B:** *"Spotless apartment, super comfortable bed and a great host. The key box was a little stiff at first but the host sent a photo of how to open it and it was no problem after that. Would stay again."*

```json
{"tone":"positive","meant":"positive","review_type":"praise","not_recommend":false,"language":"en",
 "meaning":"Spotless, comfortable stay with a helpful host; a stiff key box was solved at once",
 "primary":"none","secondary":"none","priority":"none","controllability":"none","status":"none","host_handling":"none","watch":"none",
 "primary_quote":"none","secondary_quote":"none","handling_quote":"none","also_mentioned":[]}
```
A review with no real problem produces all `none`. Teaching the model not to invent issues was a goal of its own.

The condensed logic of the system prompt, including the primary-topic order and the topic key, is in [`docs/system_prompt_logic.md`](docs/system_prompt_logic.md).

## 3. Training

| | |
|---|---|
| Base model | Llama 3.1 8B Instruct, loaded in 4-bit (NF4) |
| Method | QLoRA: rank 16, alpha 32 on all seven attention and MLP projections (42M trainable weights, 0.5%) |
| Data | 986 labelled reviews: 890 train, 96 validation, plus the 102-review sealed test |
| Loss | on the answer tokens only; each example is the system prompt, one review and the JSON |
| Settings | 2 epochs, learning rate 2e-4 cosine, effective batch 16, fp16, max length 1,536 tokens |
| Hardware | one free Kaggle T4: 2.5 minutes per step, 112 steps, about 5 hours |
| Afterwards | merge the adapter into the base weights, convert to GGUF, quantise to Q4_K_M (4.9 GB), run locally in Ollama |

![The model kept learning in the second epoch](charts/06_loss_by_epoch.svg)

Validation loss fell in both epochs (0.266 then 0.251) while training loss fell faster (0.271 then 0.172). The gap is normal for a second pass over the same data and the validation loss did not rise.

**What went wrong on the way:** memory and speed problems on the free GPU, written up in [`docs/training_notes.md`](docs/training_notes.md).

## 4. Results

All scores are on the 102 sealed test reviews, which were never seen in training. The chart shows how far fine-tuning moved the same Llama 8B compared with using it as is, with worked examples in the prompt:

![Fine-tuning beat prompting on every field](charts/04_gain_over_prompted_llama.svg)

| field | zero-shot | + worked examples | fine-tune v1 | **fine-tune v2** |
|---|---|---|---|---|
| primary topic | 39% | 44% | 73% | **82%** |
| review type | 69% | 73% | 86% | **89%** |
| secondary (effect on the guest) | 80% | 84% | 87% | **87%** |
| priority | 55% | 60% | 77% | **84%** |
| controllability | 51% | 64% | 87% | **93%** |
| status | 49% | 75% | 93% | **96%** |
| host handling | 65% | 81% | 92% | **94%** |
| watch category | 86% | 84% | 87% | **89%** |
| issues invented on the 40 praise reviews | not scored | 20 | 3 | **1** |
| quotes copied exactly | not scored | 83 of 92 | 88 of 92 | **90 of 94** |
| time per review | not scored | about 23 s (two passes) | 5.9 s | **7.1 s** |

Version 1 used 485 training reviews and a 452-token prompt. Version 2 used 986 reviews, the new multi-complaint rules and a topic key in the prompt. Fine-tune v2 produced valid JSON for 101 of the 102 reviews, and its scores are on those 101.

**Limits.**
- The test set is small (102 reviews), so read 82% against 73% as a clear improvement, not an exact number.
- The labels are somewhat subjective: they come from the agents and my own rulings, so they reflect my view of what a host can act on.

## 5. Repo map

```
analysis/portfolio_analysis.py   host-group, price, rating and review-share analysis (pure Python)
analysis/make_charts.py          draws the SVG charts in /charts
analysis/portfolio_summary.json  the aggregate numbers behind the charts (no listing-level data)
code/train_qlora_kaggle.ipynb    the training notebook (no keys; the token comes from a Kaggle secret and is never printed)
code/merge_lora.py               merge the adapter into the base model without peft
code/evaluate.py                 score a local Ollama model on your own held-out reviews
code/mask_example.py             the idea behind masking names and addresses before upload
docs/system_prompt_logic.md      the prompt rules and topic key
docs/training_notes.md           what failed and why
charts/                          all figures
```

To repeat this on your own data: download your city from Inside Airbnb, run `analysis/portfolio_analysis.py` on `listings.csv.gz`, write your own labelling guide or start from the system prompt logic in `docs/system_prompt_logic.md`, label a sealed test set first, and use the notebook with your masked data as a private dataset.
