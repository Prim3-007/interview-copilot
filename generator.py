"""
Prep Package Generator — Interview Copilot
Generates the full Markdown prep package with 15 questions, system design scenarios,
culture signals, and smart questions to ask.
"""

import re
import random
from datetime import datetime


class PrepPackageGenerator:
    """Generates a comprehensive interview preparation Markdown document."""

    # ════════════════════════════════════════════════════════════════════
    #  QUESTION BANKS
    # ════════════════════════════════════════════════════════════════════

    TECHNICAL_QUESTIONS = {
        'languages': [
            {
                'q': "Walk me through how you'd debug a memory leak in a {skill} application at scale.",
                'why': "Tests depth in {skill} — debugging at scale reveals real production experience.",
                'great': "Describes specific profiling tools (e.g., tracemalloc for Python, heap dumps for Java), a systematic isolation approach, and a real war story.",
                'good': "Mentions some debugging tools and general strategies but lacks a specific, hands-on example.",
                'red_flag': "Can only suggest 'adding print statements' or has never dealt with memory issues.",
            },
            {
                'q': "What's a design pattern in {skill} that you initially loved but later realized was a mistake? Why?",
                'why': "Probes critical thinking and maturity with {skill} — experienced devs have opinions shaped by pain.",
                'great': "Names a specific pattern, explains the context where it failed, what they replaced it with, and the lesson learned.",
                'good': "Can name a pattern and give a basic critique, but the answer feels rehearsed or hypothetical.",
                'red_flag': "Claims every pattern is great or can't name specific patterns.",
            },
        ],
        'databases': [
            {
                'q': "You need to migrate a critical production database with zero downtime. Walk me through your approach.",
                'why': "Tests operational maturity with database systems — this is a common real-world challenge.",
                'great': "Discusses dual-write strategies, shadow traffic, data validation, rollback plans, and has done it before.",
                'good': "Knows the concept of blue-green or rolling migrations but hasn't executed one end-to-end.",
                'red_flag': "Suggests 'just taking the DB offline for a bit' or shows no awareness of the complexity.",
            },
            {
                'q': "When would you denormalize a database schema? Walk me through a real example and the trade-offs.",
                'why': "Tests understanding of database design trade-offs — critical for data-heavy applications.",
                'great': "Gives a specific example with read/write trade-offs, explains caching strategies, discusses consistency implications.",
                'good': "Understands the concept but gives a textbook answer without real experience.",
                'red_flag': "Doesn't understand normalization/denormalization or always advocates for one approach.",
            },
        ],
        'cloud_infra': [
            {
                'q': "Your service is experiencing cascading failures during peak traffic. How do you design for resilience?",
                'why': "Tests cloud architecture skills — handling failure at scale is critical for the role.",
                'great': "Discusses circuit breakers, bulkheads, retry with exponential backoff, load shedding, and chaos engineering practices.",
                'good': "Mentions auto-scaling and basic retry logic but lacks depth on failure isolation patterns.",
                'red_flag': "Only solution is 'add more servers' or has never designed for failure.",
            },
            {
                'q': "How would you design a CI/CD pipeline for a microservices architecture with 50+ services?",
                'why': "Tests DevOps maturity — managing deployment complexity is a real challenge.",
                'great': "Discusses mono-repo vs multi-repo trade-offs, canary deployments, feature flags, automated rollbacks, and observability integration.",
                'good': "Can describe a basic CI/CD setup but hasn't dealt with the complexity of many services.",
                'red_flag': "Only knows manual deployment or basic single-app pipelines.",
            },
        ],
        'frontend': [
            {
                'q': "How do you approach performance optimization for a React/frontend app with 100ms render budget?",
                'why': "Tests frontend performance expertise — user experience depends on rendering speed.",
                'great': "Discusses React.memo, useMemo, virtualization, code splitting, bundle analysis, and Core Web Vitals with specific metrics from past projects.",
                'good': "Knows basic optimization techniques but hasn't measured or targeted specific performance budgets.",
                'red_flag': "No awareness of rendering performance or relies solely on framework defaults.",
            },
        ],
        'backend': [
            {
                'q': "Design an API rate limiting system that works across multiple server instances. What are the trade-offs?",
                'why': "Tests distributed systems thinking and API design skills.",
                'great': "Discusses token bucket vs sliding window, Redis-based distributed rate limiting, race conditions, and graceful degradation.",
                'good': "Understands rate limiting concepts but proposes only single-server solutions.",
                'red_flag': "Has never implemented rate limiting or doesn't understand why it's needed.",
            },
            {
                'q': "How would you handle eventual consistency in a distributed system where data accuracy is critical?",
                'why': "Tests understanding of CAP theorem trade-offs in practice.",
                'great': "Discusses SAGA pattern, outbox pattern, idempotency, compensating transactions, with real examples.",
                'good': "Understands eventual consistency conceptually but hasn't dealt with it in production.",
                'red_flag': "Assumes all systems can be strongly consistent or doesn't understand the concept.",
            },
        ],
        'data_ml': [
            {
                'q': "How would you design a feature store for a real-time ML prediction service?",
                'why': "Tests ML infrastructure knowledge — critical for production ML systems.",
                'great': "Discusses online/offline feature stores, feature drift detection, versioning, and latency requirements with specific tools (Feast, Tecton).",
                'good': "Understands the need for feature management but lacks hands-on production ML experience.",
                'red_flag': "Doesn't understand why feature engineering matters or suggests training on raw data.",
            },
        ],
        'general': [
            {
                'q': "Tell me about a time you had to make a significant architectural decision with incomplete information. What was your process?",
                'why': "Tests decision-making under uncertainty — common in fast-moving environments.",
                'great': "Describes a specific decision, the constraints, trade-offs evaluated, stakeholder alignment, and how they validated the choice.",
                'good': "Can describe the decision but doesn't articulate the systematic evaluation process.",
                'red_flag': "Claims to always have complete information or defers all decisions to seniors.",
            },
            {
                'q': "What's the most complex system you've built or significantly contributed to? Walk me through the architecture.",
                'why': "Tests technical depth and ability to communicate complex systems clearly.",
                'great': "Clear, layered explanation with data flow, failure modes, scaling considerations, and honest discussion of what they'd change.",
                'good': "Can describe the system at a high level but lacks depth on specific design choices.",
                'red_flag': "Can't articulate the system's architecture or only worked on isolated components without understanding the whole.",
            },
        ],
    }

    SYSTEM_DESIGN_SCENARIOS = {
        'e-commerce': [
            {
                'title': 'Design a Real-Time Inventory Management System',
                'prompt': "Design a system that tracks inventory across multiple warehouses in real-time, handles flash sales with 10x normal traffic, and ensures no overselling.",
                'key_areas': ['Distributed locking', 'Event sourcing', 'Cache invalidation', 'Queue management'],
            },
            {
                'title': 'Design a Recommendation Engine',
                'prompt': "Design a product recommendation system that serves personalized suggestions in <100ms, handles cold-start for new users, and updates with real-time browsing behavior.",
                'key_areas': ['Collaborative filtering', 'Feature store', 'A/B testing', 'Real-time streaming'],
            },
        ],
        'fintech': [
            {
                'title': 'Design a Fraud Detection System',
                'prompt': "Design a real-time fraud detection system for a payment platform processing 10K transactions/second. It must flag suspicious transactions within 500ms while maintaining <0.1% false positive rate.",
                'key_areas': ['Stream processing', 'ML inference at scale', 'Rule engine', 'Feedback loops'],
            },
            {
                'title': 'Design a Ledger System',
                'prompt': "Design a double-entry ledger system that handles millions of transactions daily, supports multi-currency, and provides audit trails with full transaction history.",
                'key_areas': ['ACID transactions', 'Event sourcing', 'Reconciliation', 'Audit logging'],
            },
        ],
        'social': [
            {
                'title': 'Design a News Feed System',
                'prompt': "Design a news feed system for a social platform with 100M users. It should show personalized content, handle viral posts, and update in near-real-time.",
                'key_areas': ['Fan-out strategies', 'Ranking algorithms', 'Caching layers', 'Content delivery'],
            },
            {
                'title': 'Design a Real-Time Chat System',
                'prompt': "Design a messaging system supporting 1-on-1 and group chats with read receipts, typing indicators, and offline message delivery.",
                'key_areas': ['WebSockets', 'Message ordering', 'Presence detection', 'Data partitioning'],
            },
        ],
        'saas': [
            {
                'title': 'Design a Multi-Tenant SaaS Platform',
                'prompt': "Design a multi-tenant SaaS platform that supports data isolation, per-tenant customization, and can handle tenants ranging from 10 to 10M users.",
                'key_areas': ['Tenant isolation', 'Schema design', 'Rate limiting per tenant', 'Horizontal scaling'],
            },
            {
                'title': 'Design a Real-Time Collaboration System',
                'prompt': "Design a collaborative document editing system (like Google Docs) that supports concurrent editing by 100+ users on the same document.",
                'key_areas': ['CRDTs/OT', 'Conflict resolution', 'Cursor presence', 'Version history'],
            },
        ],
        'healthtech': [
            {
                'title': 'Design a Patient Records System',
                'prompt': "Design an EHR system that handles millions of patient records with strict HIPAA compliance, supports real-time access by multiple providers, and maintains full audit trails.",
                'key_areas': ['Data encryption', 'Access control', 'Audit logging', 'Interoperability (HL7/FHIR)'],
            },
        ],
        'general': [
            {
                'title': 'Design a URL Shortener at Scale',
                'prompt': "Design a URL shortening service that handles 1B+ URLs, supports analytics, custom aliases, and serves redirects in <10ms globally.",
                'key_areas': ['Hash generation', 'Global CDN', 'Analytics pipeline', 'Cache strategy'],
            },
            {
                'title': 'Design a Notification System',
                'prompt': "Design a notification system that supports email, SMS, push, and in-app channels, handles user preferences, and can deliver 1M notifications per minute.",
                'key_areas': ['Priority queues', 'Channel routing', 'Delivery guarantees', 'Template engine'],
            },
            {
                'title': 'Design a Job Scheduling System',
                'prompt': "Design a distributed job scheduling system that handles recurring jobs, retries with backoff, job dependencies, and at-least-once delivery guarantees.",
                'key_areas': ['Distributed locking', 'Queue management', 'Failure handling', 'Monitoring'],
            },
        ],
    }

    BEHAVIORAL_QUESTIONS = [
        {
            'q': "Tell me about a time you strongly disagreed with a technical decision made by your team. How did you handle it?",
            'tests': "Conflict resolution & communication",
            'great': "Describes the specific disagreement, how they presented data/evidence, the outcome (even if they were overruled), and what they learned.",
            'good': "Gives a relevant example but the narrative lacks specificity or measurable outcome.",
            'red_flag': "Says they never disagree, blames others, or describes going around the decision-maker.",
        },
        {
            'q': "Describe a project that failed or significantly missed its goals. What was your role and what did you learn?",
            'tests': "Accountability & growth mindset",
            'great': "Owns their specific contribution to the failure, describes concrete process changes they implemented afterward, shows genuine learning.",
            'good': "Acknowledges a failure but focuses more on external factors than personal accountability.",
            'red_flag': "Claims to have never failed, or fully blames external factors / team members.",
        },
        {
            'q': "Tell me about a time you had to deliver results with significant ambiguity — unclear requirements, shifting priorities, or missing information.",
            'tests': "Comfort with ambiguity & ownership",
            'great': "Shows how they structured the ambiguity (created a framework, ran experiments, got stakeholder alignment), delivered incrementally, and managed expectations.",
            'good': "Can describe the situation but was more reactive than proactive in managing the ambiguity.",
            'red_flag': "Froze, waited for explicit direction, or over-engineered due to uncertainty.",
        },
        {
            'q': "How have you mentored or up-leveled a teammate? What was the outcome?",
            'tests': "Leadership & people development",
            'great': "Specific example with a structured approach (pairing, code reviews, stretch assignments), measurable outcome (promotion, skill acquisition).",
            'good': "Has mentored informally but can't point to a structured approach or specific outcome.",
            'red_flag': "Has never mentored anyone or sees it as 'not my job'.",
        },
        {
            'q': "Describe a time you shipped something that directly impacted a business metric. How did you measure success?",
            'tests': "Business impact awareness & data-driven mindset",
            'great': "Connects technical work to specific business metrics (revenue, conversion, latency → UX), describes the measurement framework, and quantifies the impact.",
            'good': "Can describe the technical achievement but struggles to connect it to business outcomes.",
            'red_flag': "Shows no interest in or awareness of how their work impacts the business.",
        },
        {
            'q': "Tell me about a time you had to rapidly learn a new technology or domain to deliver a project.",
            'tests': "Learning agility & adaptability",
            'great': "Describes a systematic learning approach, leveraged specific resources, delivered successfully within constraints, and can teach what they learned.",
            'good': "Learned something new but took longer than ideal or relied heavily on others.",
            'red_flag': "Resists learning new things or claims to already know everything needed.",
        },
        {
            'q': "How do you prioritize when you have three urgent requests from different stakeholders?",
            'tests': "Prioritization & stakeholder management",
            'great': "Uses a framework (impact vs effort, alignment with team goals), communicates trade-offs transparently, and renegotiates timelines proactively.",
            'good': "Can describe how they'd prioritize but defaults to 'whoever asks loudest' or 'first come first served'.",
            'red_flag': "Has no framework, tries to do everything simultaneously, or always defers to manager.",
        },
    ]

    SMART_QUESTIONS = [
        {
            'q': "What does the on-call rotation look like for this team, and how do you handle incident retrospectives?",
            'signal': "Shows you care about operational maturity and learning culture.",
        },
        {
            'q': "What's the biggest technical debt item on the team's radar right now, and what's the plan for addressing it?",
            'signal': "Demonstrates you think long-term and want to understand the real state of the codebase.",
        },
        {
            'q': "How does the team decide what to build next? What's the process from idea to production?",
            'signal': "Shows interest in team processes and how engineering and product collaborate.",
        },
        {
            'q': "What does success look like for this role in the first 90 days?",
            'signal': "Shows you're already thinking about how to deliver impact quickly.",
        },
        {
            'q': "Can you tell me about a recent project the team shipped that you're particularly proud of?",
            'signal': "Gets the interviewer talking about real work and reveals what the team values.",
        },
        {
            'q': "How has the team's tech stack evolved in the last year, and what's driving those changes?",
            'signal': "Shows awareness that tech choices evolve and you want to understand the trajectory.",
        },
        {
            'q': "What's the team's approach to testing and deployment? How often do you ship to production?",
            'signal': "Reveals engineering maturity and how much you'll be blocked by process.",
        },
        {
            'q': "What's the most challenging part of working here that might not be obvious from the outside?",
            'signal': "A direct, honest question that can reveal culture truths you won't find on the careers page.",
        },
    ]

    # ════════════════════════════════════════════════════════════════════
    #  GENERATION
    # ════════════════════════════════════════════════════════════════════

    def generate(self, company, role, analysis, research_data=None):
        """Generate the full prep package Markdown document."""
        candidate_name = self._extract_candidate_name(analysis)
        now = datetime.now().strftime('%B %d, %Y')

        sections = [
            self._header(candidate_name, role, company, now),
            self._executive_summary(analysis, research_data),
            self._tech_stack_reality(analysis, research_data),
            self._skills_matrix(analysis),
            self._flags_section(analysis),
            self._technical_questions(analysis),
            self._system_design_section(company, research_data),
            self._behavioral_questions(analysis, research_data),
            self._culture_signals(research_data),
            self._smart_questions(company, research_data),
            self._interview_strategy(analysis, research_data),
        ]

        return '\n\n'.join(sections)

    def _extract_candidate_name(self, analysis):
        """Try to extract candidate name from resume skills/text. Fallback to 'Candidate'."""
        return 'Candidate'

    def _header(self, name, role, company, date):
        return f"""# 🎯 Interview Prep Package: {name}

> **Role**: {role}
> **Company**: {company}
> **Generated**: {date}
> **Powered by**: Interview Copilot (AI-Driven Analysis)

---"""

    def _executive_summary(self, analysis, research):
        score = analysis.get('match_score', 50)
        green = len(analysis.get('green_flags', []))
        yellow = len(analysis.get('yellow_flags', []))
        red = len(analysis.get('red_flags', []))

        if score >= 70:
            verdict = "**Strong Match** ✅"
            emoji = "🟢"
            summary = "The candidate's profile aligns well with the role requirements."
        elif score >= 45:
            verdict = "**Conditional Match** ⚠️"
            emoji = "🟡"
            summary = "The candidate has relevant experience but has notable gaps that should be probed."
        else:
            verdict = "**Weak Match** ❌"
            emoji = "🔴"
            summary = "Significant gaps exist between the role requirements and the candidate's demonstrated experience."

        return f"""## 1. Executive Summary

{emoji} **Overall Match Score: {score}%** — {verdict}

{summary}

- 🟢 **{green}** direct skill matches (Green Flags)
- 🟡 **{yellow}** transferable/adjacent skills (Yellow Flags)
- 🔴 **{red}** gaps requiring probing (Red Flags)

---"""

    def _tech_stack_reality(self, analysis, research):
        lines = ["## 2. Tech Stack Reality Check", ""]
        lines.append("*What they actually use vs. what the JD says.*")
        lines.append("")

        added_content = False

        if research and research.get('tech_stack'):
            tech_data = research['tech_stack']
            detected = tech_data.get('detected_technologies', [])

            if detected:
                lines.append("### Technologies Detected via Research")
                lines.append("")
                lines.append("| Technology | Source |")
                lines.append("|---|---|")
                for tech in detected[:15]:
                    lines.append(f"| {tech.title()} | Web Research |")
                lines.append("")
                added_content = True

            # GitHub languages
            if research.get('github_repos', {}).get('languages'):
                lines.append("### GitHub Repository Languages")
                lines.append("")
                langs = research['github_repos']['languages']
                lines.append("| Language | # Repos |")
                lines.append("|---|---|")
                for lang, count in list(langs.items())[:10]:
                    lines.append(f"| {lang} | {count} |")
                lines.append("")
                added_content = True

            # Notable repos
            if research.get('github_repos', {}).get('repos'):
                lines.append("### Notable Open-Source Repos")
                lines.append("")
                for repo in research['github_repos']['repos'][:5]:
                    desc = repo.get('description', 'No description') or 'No description'
                    lang = repo.get('language', '—') or '—'
                    stars = repo.get('stars', 0)
                    lines.append(f"- **{repo['name']}** ({lang}, ⭐ {stars}) — {desc}")
                lines.append("")
                added_content = True

            # Engineering blog topics
            if research.get('engineering_blog', {}).get('posts'):
                lines.append("### Engineering Blog Highlights")
                lines.append("")
                for post in research['engineering_blog']['posts'][:4]:
                    lines.append(f"- [{post['title']}]({post['url']})")
                    if post.get('snippet'):
                        lines.append(f"  > {post['snippet'][:150]}...")
                lines.append("")
                added_content = True

            if tech_data.get('sources'):
                lines.append("### Sources")
                lines.append("")
                for src in tech_data['sources'][:4]:
                    lines.append(f"- [{src['title']}]({src['url']})")
                lines.append("")
                added_content = True

        if not added_content:
            lines.append("*No specific public tech stack data could be verifiably detected for this company right now.*")
            lines.append("")

        lines.append("---")
        return '\n'.join(lines)

    def _skills_matrix(self, analysis):
        lines = ["## 3. Skills & Experience Matrix", ""]
        lines.append("| Requirement (JD) | Candidate Evidence | Match |")
        lines.append("|---|---|---|")

        for flag in analysis.get('green_flags', []):
            lines.append(
                f"| {flag['skill']} | ✅ Matched: {flag['matched_with']} "
                f"({flag['similarity']:.0%}) | 🟢 |"
            )

        for flag in analysis.get('yellow_flags', []):
            lines.append(
                f"| {flag['skill']} | ⚠️ Closest: {flag['closest_match']} "
                f"({flag['similarity']:.0%}) | 🟡 |"
            )

        for flag in analysis.get('red_flags', []):
            lines.append(
                f"| {flag['skill']} | ❌ No strong match "
                f"({flag['similarity']:.0%}) | 🔴 |"
            )

        lines.append("")
        lines.append("---")
        return '\n'.join(lines)

    def _flags_section(self, analysis):
        lines = []

        # Green flags
        lines.append("## 4. Green Flags (Strengths)")
        lines.append("")
        greens = analysis.get('green_flags', [])
        if greens:
            for f in greens:
                lines.append(
                    f"- ✅ **{f['skill']}** → matches '{f['matched_with']}' "
                    f"(similarity: {f['similarity']:.0%})"
                )
        else:
            lines.append("- No direct matches found.")
        lines.append("")

        # Achievements
        achievements = analysis.get('experience', {}).get('achievements', [])
        if achievements:
            lines.append("### Notable Achievements from Resume")
            lines.append("")
            for a in achievements[:5]:
                lines.append(f"- 📊 {a}")
            lines.append("")

        # Red flags
        lines.append("## 5. Red Flags (Gaps & Risks)")
        lines.append("")
        reds = analysis.get('red_flags', [])
        if reds:
            for f in reds:
                lines.append(f"- 🔴 **{f['skill']}** — {f['reason']}")
        else:
            lines.append("- No significant gaps detected.")
        lines.append("")

        # Yellow flags
        lines.append("## 6. Yellow Flags (Transferable Skills)")
        lines.append("")
        yellows = analysis.get('yellow_flags', [])
        if yellows:
            for f in yellows:
                lines.append(f"- 🟡 **{f['skill']}** — {f['positioning']}")
        else:
            lines.append("- No transferable skills flagged.")
        lines.append("")

        lines.append("---")
        return '\n'.join(lines)

    def _technical_questions(self, analysis):
        """Generate 5 technical stress-test questions based on gaps."""
        lines = ["## 7. Stress-Test Technical Questions", ""]
        lines.append("*Focused on Red Flags and Yellow Flags to probe depth in weak areas.*")
        lines.append("")

        # Determine which categories have gaps
        red_categories = set()
        yellow_categories = set()
        for f in analysis.get('red_flags', []):
            skill = f['skill'].lower()
            for cat, skills in ResumeAnalyzer_SKILL_CATEGORIES.items():
                if skill in skills:
                    red_categories.add(cat)
                    break
            else:
                red_categories.add('general')

        for f in analysis.get('yellow_flags', []):
            skill = f['skill'].lower()
            for cat, skills in ResumeAnalyzer_SKILL_CATEGORIES.items():
                if skill in skills:
                    yellow_categories.add(cat)
                    break

        # Select questions from relevant categories
        selected = []
        priority_cats = list(red_categories) + list(yellow_categories)
        if not priority_cats:
            priority_cats = ['general', 'backend', 'cloud_infra']

        # Get gap skills for template filling
        gap_skills = [f['skill'] for f in analysis.get('red_flags', [])][:5]
        if not gap_skills:
            gap_skills = [f['skill'] for f in analysis.get('yellow_flags', [])][:5]
        if not gap_skills:
            gap_skills = ['the technology']

        for cat in priority_cats:
            questions = self.TECHNICAL_QUESTIONS.get(cat, self.TECHNICAL_QUESTIONS['general'])
            for q in questions:
                if len(selected) >= 5:
                    break
                skill_fill = gap_skills[len(selected) % len(gap_skills)]
                selected.append({
                    'q': q['q'].replace('{skill}', skill_fill),
                    'why': q['why'].replace('{skill}', skill_fill),
                    'great': q['great'],
                    'good': q['good'],
                    'red_flag': q['red_flag'],
                })
            if len(selected) >= 5:
                break

        # Fill remaining with general questions
        while len(selected) < 5:
            for q in self.TECHNICAL_QUESTIONS['general']:
                if len(selected) >= 5:
                    break
                skill_fill = gap_skills[len(selected) % len(gap_skills)]
                selected.append({
                    'q': q['q'].replace('{skill}', skill_fill),
                    'why': q['why'].replace('{skill}', skill_fill),
                    'great': q['great'],
                    'good': q['good'],
                    'red_flag': q['red_flag'],
                })

        for i, q in enumerate(selected[:5], 1):
            lines.append(f"### Q{i}: {q['q']}")
            lines.append(f"**Why This Matters**: {q['why']}")
            lines.append("")
            lines.append("| Response Level | What to Look For |")
            lines.append("|---|---|")
            lines.append(f"| ✅ Great | {q['great']} |")
            lines.append(f"| ☑️ Good | {q['good']} |")
            lines.append(f"| ❌ Red Flag | {q['red_flag']} |")
            lines.append("")

        lines.append("---")
        return '\n'.join(lines)

    def _system_design_section(self, company, research):
        """Generate 5 system design scenarios relevant to the company's domain."""
        lines = ["## 8. System Design Scenarios", ""]
        lines.append("*Based on the company's products and industry.*")
        lines.append("")

        # Determine company domain
        domain = self._detect_domain(company, research)
        scenarios = self.SYSTEM_DESIGN_SCENARIOS.get(domain, [])
        general = self.SYSTEM_DESIGN_SCENARIOS.get('general', [])

        all_scenarios = scenarios + general
        selected = all_scenarios[:5]

        if not selected:
            selected = general[:5]

        for i, s in enumerate(selected, 1):
            lines.append(f"### Scenario {i}: {s['title']}")
            lines.append("")
            lines.append(f"> {s['prompt']}")
            lines.append("")
            lines.append("**Key Areas to Evaluate:**")
            for area in s['key_areas']:
                lines.append(f"- {area}")
            lines.append("")

        lines.append("---")
        return '\n'.join(lines)

    def _detect_domain(self, company, research):
        """Detect the company's domain from research data."""
        if not research:
            return 'general'

        text = research.get('company_info', {}).get('description', '').lower()
        text += ' ' + ' '.join(
            s.get('snippet', '') for s in
            research.get('tech_stack', {}).get('sources', [])
        ).lower()

        domain_keywords = {
            'fintech': ['payment', 'financial', 'banking', 'fintech', 'lending', 'insurance', 'trading', 'crypto'],
            'e-commerce': ['e-commerce', 'ecommerce', 'marketplace', 'retail', 'shopping', 'commerce'],
            'social': ['social', 'messaging', 'community', 'content', 'media', 'feed'],
            'saas': ['saas', 'platform', 'b2b', 'enterprise', 'software as a service', 'analytics'],
            'healthtech': ['health', 'medical', 'clinical', 'healthcare', 'patient', 'pharma'],
        }

        for domain, keywords in domain_keywords.items():
            for kw in keywords:
                if kw in text:
                    return domain

        return 'general'

    def _behavioral_questions(self, analysis, research):
        """Select 5 behavioral questions."""
        lines = ["## 9. Cultural / Behavioral Questions", ""]

        # Customize based on culture signals
        culture_themes = []
        if research and research.get('culture_signals', {}).get('themes'):
            culture_themes = research['culture_signals']['themes']

        selected = random.sample(
            self.BEHAVIORAL_QUESTIONS,
            min(5, len(self.BEHAVIORAL_QUESTIONS))
        )

        for i, q in enumerate(selected, 1):
            lines.append(f"### Q{i}: {q['q']}")
            lines.append(f"**Tests**: {q['tests']}")
            lines.append("")
            lines.append("| Response Level | What to Look For |")
            lines.append("|---|---|")
            lines.append(f"| ✅ Great | {q['great']} |")
            lines.append(f"| ☑️ Good | {q['good']} |")
            lines.append(f"| ❌ Red Flag | {q['red_flag']} |")
            lines.append("")

        lines.append("---")
        return '\n'.join(lines)

    def _culture_signals(self, research):
        """Culture signals from web research."""
        lines = ["## 10. Culture Signals", ""]

        if research and research.get('culture_signals'):
            culture = research['culture_signals']
            themes = culture.get('themes', [])

            if themes:
                lines.append("### Detected Culture Themes")
                lines.append("")
                theme_emojis = {
                    'fast-paced': '⚡', 'work-life balance': '⚖️',
                    'collaborative': '🤝', 'innovative': '💡',
                    'startup culture': '🚀', 'mission-driven': '🎯',
                    'competitive': '🏆', 'learning culture': '📚',
                    'inclusive': '🌍', 'bureaucratic': '📋',
                    'high pressure': '🔥', 'transparent': '🔍',
                }
                for theme in themes:
                    emoji = theme_emojis.get(theme, '•')
                    lines.append(f"- {emoji} **{theme.title()}**")
                lines.append("")

            sources = culture.get('sources', [])
            if sources:
                lines.append("### Sources")
                lines.append("")
                for src in sources[:4]:
                    lines.append(f"- [{src['title']}]({src['url']})")
                    if src.get('snippet'):
                        lines.append(f"  > {src['snippet'][:150]}")
                lines.append("")
        else:
            lines.append("*No culture data available. Provide a company name to enable Glassdoor research.*")
            lines.append("")

        lines.append("---")
        return '\n'.join(lines)

    def _smart_questions(self, company, research):
        """Generate 5 smart questions to ask the interviewer."""
        lines = ["## 11. Smart Questions to Ask the Interviewer", ""]
        lines.append("*These show domain awareness and genuine interest.*")
        lines.append("")

        selected = random.sample(
            self.SMART_QUESTIONS,
            min(5, len(self.SMART_QUESTIONS))
        )

        # Add company-specific questions if we have research data
        if research and research.get('github_repos', {}).get('repos'):
            repo = research['github_repos']['repos'][0]
            selected[0] = {
                'q': f"I noticed {company} has open-source projects like **{repo['name']}**. "
                     f"How does the team balance open-source contributions with product work?",
                'signal': "Shows you've done your homework and understand their OSS involvement.",
            }

        if research and research.get('engineering_blog', {}).get('posts'):
            post = research['engineering_blog']['posts'][0]
            title = post.get('title', 'a recent blog post')
            selected[-1] = {
                'q': f"I read your engineering blog post '{title}'. "
                     f"How has the approach described there evolved since it was published?",
                'signal': "Demonstrates deep research and genuine curiosity about their engineering decisions.",
            }

        for i, q in enumerate(selected[:5], 1):
            lines.append(f"### {i}. \"{q['q']}\"")
            lines.append(f"*💡 Signal: {q['signal']}*")
            lines.append("")

        lines.append("---")
        return '\n'.join(lines)

    def _interview_strategy(self, analysis, research):
        """Recommended interview strategy."""
        lines = ["## 12. Interview Strategy Notes", ""]

        # Focus areas
        lines.append("### Recommended Focus Areas")
        lines.append("")

        red_count = len(analysis.get('red_flags', []))
        green_count = len(analysis.get('green_flags', []))

        if red_count > green_count:
            lines.append("- ⚠️ **Heavy probing on gaps** — significant mismatches require deep exploration.")
            lines.append("- Look for evidence of learning velocity to compensate for skill gaps.")
        else:
            lines.append("- ✅ **Depth check on claimed strengths** — verify the candidate truly has the expertise they claim.")
            lines.append("- Probe for trade-off awareness and architectural decision-making.")

        lines.append("- 🏗️ **System design** — assess ability to think at scale and make pragmatic trade-offs.")
        lines.append("- 🤝 **Cultural fit** — evaluate alignment with team dynamics and company values.")
        lines.append("")

        # Time allocation
        lines.append("### Suggested Time Allocation (60-min Interview)")
        lines.append("")
        lines.append("| Section | Time | Focus |")
        lines.append("|---|---|---|")
        lines.append("| Intro & Background | 5 min | Set the stage, candidate summary |")
        lines.append("| Technical Deep-Dive | 20 min | Stress-test questions on gaps |")
        lines.append("| System Design | 20 min | Whiteboard scenario |")
        lines.append("| Behavioral | 10 min | Cultural fit questions |")
        lines.append("| Candidate Questions | 5 min | Let them ask their prepared questions |")
        lines.append("")

        # Follow-up topics
        lines.append("### Follow-Up Topics to Probe")
        lines.append("")
        for flag in analysis.get('red_flags', [])[:3]:
            lines.append(f"- 🔍 Dig deeper into **{flag['skill']}** — {flag['reason']}")
        for flag in analysis.get('yellow_flags', [])[:2]:
            lines.append(f"- 🔍 Explore transferability of **{flag['skill']}** — {flag['positioning']}")

        if not analysis.get('red_flags') and not analysis.get('yellow_flags'):
            lines.append("- 🔍 Probe for depth beyond surface-level skill claims")
            lines.append("- 🔍 Assess architectural decision-making and trade-off analysis")

        return '\n'.join(lines)


# ── Helper: Access skill categories from analyzer ─────────────────────

ResumeAnalyzer_SKILL_CATEGORIES = {
    'languages': {
        'python', 'java', 'javascript', 'typescript', 'go', 'golang', 'rust',
        'c++', 'c#', 'ruby', 'php', 'scala', 'kotlin', 'swift', 'dart',
        'sql', 'r', 'matlab', 'perl', 'lua', 'elixir', 'clojure', 'haskell',
    },
    'frontend': {
        'react', 'angular', 'vue', 'svelte', 'next.js', 'nextjs', 'nuxt',
        'html', 'css', 'sass', 'tailwind', 'bootstrap', 'webpack', 'vite',
    },
    'backend': {
        'node.js', 'nodejs', 'django', 'flask', 'fastapi', 'spring',
        'spring boot', 'express', 'rails', 'laravel', 'gin', 'fiber',
        'graphql', 'grpc', 'rest', 'microservices', 'serverless',
    },
    'databases': {
        'postgresql', 'postgres', 'mysql', 'mongodb', 'redis', 'elasticsearch',
        'cassandra', 'dynamodb', 'neo4j', 'sqlite', 'clickhouse',
    },
    'cloud_infra': {
        'aws', 'gcp', 'google cloud', 'azure', 'docker', 'kubernetes', 'k8s',
        'terraform', 'ansible', 'ci/cd', 'jenkins', 'github actions',
    },
    'data_ml': {
        'machine learning', 'deep learning', 'tensorflow', 'pytorch',
        'scikit-learn', 'pandas', 'numpy', 'spark', 'kafka', 'airflow',
        'data pipeline', 'etl', 'nlp', 'computer vision', 'llm',
    },
}
