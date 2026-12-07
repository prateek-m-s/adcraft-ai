"""Bounded campaign workflow, with no external publishing permissions."""
import json
from dataclasses import dataclass, asdict

CHANNELS = ('Instagram', 'LinkedIn', 'Google Search', 'Email')

@dataclass(frozen=True)
class Brief:
    brand: str
    product: str
    audience: str
    goal: str
    voice: str
    channels: tuple[str, ...]
    days: int
    budget: float
    facts: str = ''

    def validate(self):
        if not all(x.strip() for x in (self.brand, self.product, self.audience)):
            raise ValueError('Brand, product and audience are required.')
        if not self.channels or len(set(self.channels)) != len(self.channels) or not set(self.channels) <= set(CHANNELS):
            raise ValueError('Select at least one valid channel.')
        if not 3 <= self.days <= 14 or not 0 <= self.budget <= 10_000_000:
            raise ValueError('Invalid duration or budget.')


def strings(obj, keys):
    if not isinstance(obj, dict) or any(not isinstance(obj.get(k), str) or not obj[k].strip() for k in keys):
        raise ValueError('AI returned incomplete text fields: ' + ', '.join(keys))


def validate_strategy(s, b):
    strings(s, ('big_idea', 'positioning', 'audience_insight', 'test_hypothesis', 'metric'))
    w = s.get('weights')
    if not isinstance(w, dict) or set(w) != set(b.channels) or any(type(v) not in (int, float) or not 0 <= v <= 100 for v in w.values()) or sum(w.values()) <= 0:
        raise ValueError('Invalid channel allocation.')


def validate_creative(c, channel):
    strings(c, ('headline_a','copy_a','headline_b','copy_b','cta','visual_brief'))
    if channel == 'Google Search' and any(len(c[k]) > n for k,n in [('headline_a',30),('headline_b',30),('copy_a',90),('copy_b',90)]):
        raise ValueError('Google Search headline/description exceeds the 30/90 character limit.')


def allocate(b, weights):
    # Integer paise with largest remainder; total is conserved exactly.
    total = round(b.budget * 100)
    raw = [total * weights[c] / sum(weights.values()) for c in b.channels]
    parts = [int(v) for v in raw]
    for i in sorted(range(len(raw)), key=lambda i: raw[i]-parts[i], reverse=True)[:total-sum(parts)]:
        parts[i] += 1
    return {c: p/100 for c,p in zip(b.channels,parts)}


def run_campaign(b, ask, progress=lambda _: None):
    b.validate()
    trace = []
    def call(role, instruction, context):
        progress(role)
        trace.append(role)
        return ask(role, instruction, context)
    ctx = asdict(b)
    s = call('Strategist', 'Return JSON with big_idea, positioning, audience_insight, test_hypothesis, metric (strings) and weights (object: each selected channel mapped to numeric relative budget weight 0-100). Choose a meaningful single-variable A/B test.', ctx)
    validate_strategy(s,b)
    creatives = {}
    for ch in b.channels:
        instruction = 'Return JSON with headline_a, copy_a, headline_b, copy_b, cta, visual_brief (all strings). A/B variants should isolate the strategy test variable. Adapt format to channel; for Google Search headlines <=30 characters and descriptions <=90 characters. Email headlines are subject lines. Do not invent prices, testimonials, discounts, statistics or product claims.'
        creatives[ch] = call('Creative / '+ch, instruction, {'brief':ctx,'strategy':s,'channel':ch})
        validate_creative(creatives[ch],ch)
    def audit():
        a = call('Brand & claims reviewer', 'Return JSON with summary (string), revise (object mapping selected channel names to nonempty revision instructions for problematic copy; empty object if no changes). Check factual claims against supplied facts, brand voice, A/B isolation, and channel fit. Flag unverifiable claims and avoid guarantees.', {'brief':ctx,'strategy':s,'creatives':creatives})
        strings(a,('summary',))
        r = a.get('revise')
        if not isinstance(r,dict) or not set(r) <= set(b.channels) or any(not isinstance(v,str) or not v.strip() for v in r.values()):
            raise ValueError('Invalid reviewer routing.')
        return a
    first = audit()
    final = first
    if first['revise']:
        for ch,feedback in first['revise'].items():
            creatives[ch] = call('Revision / '+ch, 'Revise according to feedback. Return full JSON with headline_a, copy_a, headline_b, copy_b, cta, visual_brief strings; Google Search limits 30/90 characters. Do not introduce unsupported claims.', {'brief':ctx,'strategy':s,'channel':ch,'previous':creatives[ch],'feedback':feedback})
            validate_creative(creatives[ch],ch)
        final = audit()
    calendar = []
    for i in range(b.days):
        ch = b.channels[i%len(b.channels)]
        calendar.append({'Day':i+1,'Channel':ch,'Action': 'Prepare / launch A/B test' if i<len(b.channels) else 'Review results / continue test', 'Asset': 'A + B', 'Metric':s['metric']})
    return {'brief':ctx,'strategy':s,'creatives':creatives,'budget':allocate(b,s['weights']),'calendar':calendar,'initial_review':first,'review':final,'trace':trace,'status':'Needs human revision' if final['revise'] else 'Ready for human review'}


def forecast(budget, cpc, conversion):
    if budget < 0 or cpc <= 0 or not 0 <= conversion <= 100:
        raise ValueError('Invalid scenario inputs.')
    clicks = budget/cpc
    return clicks, clicks*conversion/100


def demo_ask(role, instruction, context):
    if role == 'Strategist':
        return dict(big_idea='Make the next step simple', positioning='An approachable introduction to '+context['brand'], audience_insight='Hypothesis: clear benefits reduce hesitation.',test_hypothesis='A question-led headline versus a direct headline may change click rate.',metric='Click-through rate',weights={c:1 for c in context['channels']})
    if role == 'Brand & claims reviewer':
        return {'summary':'Simulated review: sample uses generic language; human must confirm product facts and channel fit.','revise':{}}
    return dict(headline_a='Ready to explore?',headline_b='Explore today',copy_a='Discover what we offer and decide if it fits your needs.',copy_b='Discover what we offer and decide if it fits your needs.',cta='Learn more',visual_brief='Use original product photography and a clean brand-colour background.')
