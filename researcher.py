"""
Web Research Module — Interview Copilot
Researches company tech stack, culture, engineering blog, and GitHub repos.
All free — uses DuckDuckGo search (no API key needed).
"""

import re
import json
import requests
from bs4 import BeautifulSoup

# Try importing duckduckgo_search; graceful fallback if unavailable
try:
    from duckduckgo_search import DDGS
    HAS_DDGS = True
except ImportError:
    HAS_DDGS = False


class WebResearcher:
    """Performs live web research on a company to enrich interview preparation."""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
                          'AppleWebKit/537.36 (KHTML, like Gecko) '
                          'Chrome/120.0.0.0 Safari/537.36'
        })

    def research_company(self, company_name, role_title):
        """
        Run all research tasks for a company. Returns a dict with all findings.
        Gracefully handles failures — partial results are still useful.
        """
        results = {
            'company_name': company_name,
            'role_title': role_title,
            'tech_stack': [],
            'culture_signals': [],
            'engineering_blog': [],
            'github_repos': [],
            'interview_insights': [],
            'company_info': {},
            'errors': []
        }

        # Run each research task independently so one failure doesn't block others
        try:
            results['tech_stack'] = self._research_tech_stack(company_name)
        except Exception as e:
            results['errors'].append(f"Tech stack research: {str(e)}")

        try:
            results['culture_signals'] = self._research_culture(company_name)
        except Exception as e:
            results['errors'].append(f"Culture research: {str(e)}")

        try:
            results['engineering_blog'] = self._research_eng_blog(company_name)
        except Exception as e:
            results['errors'].append(f"Engineering blog research: {str(e)}")

        try:
            results['github_repos'] = self._research_github(company_name)
        except Exception as e:
            results['errors'].append(f"GitHub research: {str(e)}")

        try:
            results['interview_insights'] = self._research_interviews(company_name, role_title)
        except Exception as e:
            results['errors'].append(f"Interview research: {str(e)}")

        try:
            results['company_info'] = self._research_company_info(company_name)
        except Exception as e:
            results['errors'].append(f"Company info research: {str(e)}")

        return results

    def _search(self, query, max_results=5, retries=3):
        """Search using DuckDuckGo (free, no API key). Handles rate limits with retries."""
        if not HAS_DDGS:
            return []
            
        import time
        for attempt in range(retries):
            try:
                with DDGS() as ddgs:
                    results = list(ddgs.text(query, max_results=max_results))
                if results:
                    return [
                        {
                            'title': r.get('title', ''),
                            'snippet': r.get('body', ''),
                            'url': r.get('href', '')
                        }
                        for r in results
                    ]
            except Exception as e:
                if attempt == retries - 1:
                    print(f"[_search warning] DDG search failed for '{query}' after {retries} attempts: {e}", file=sys.stderr)
            
            # If we get here, either empty results (rate limit) or exception, wait and retry
            time.sleep(1.5 * (attempt + 1))
            
        return []

    def _fetch_page_text(self, url, max_length=3000):
        """Fetch and extract clean text from a URL."""
        try:
            resp = self.session.get(url, timeout=10)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, 'lxml')

            # Remove script/style elements
            for tag in soup(['script', 'style', 'nav', 'footer', 'header']):
                tag.decompose()

            text = soup.get_text(separator='\n', strip=True)
            # Collapse whitespace
            text = re.sub(r'\n{3,}', '\n\n', text)
            return text[:max_length]
        except Exception:
            return ""

    # ── Tech Stack Research ──────────────────────────────────────────────

    def _research_tech_stack(self, company):
        """Search for what technologies the company actually uses."""
        queries = [
            f"{company} tech stack engineering",
            f"{company} technology stack stackshare",
            f'site:stackshare.io "{company}"',
        ]

        all_results = []
        for q in queries:
            results = self._search(q, max_results=3)
            all_results.extend(results)

        # Deduplicate by URL
        seen_urls = set()
        unique = []
        for r in all_results:
            if r['url'] not in seen_urls:
                seen_urls.add(r['url'])
                unique.append(r)

        # Try to extract tech keywords from snippets
        tech_keywords = self._extract_tech_keywords(
            ' '.join(r['snippet'] for r in unique)
        )

        return {
            'sources': unique[:6],
            'detected_technologies': tech_keywords
        }

    def _extract_tech_keywords(self, text):
        """Extract technology names from text using a curated keyword list."""
        tech_terms = {
            # Languages
            'python', 'java', 'javascript', 'typescript', 'go', 'golang', 'rust',
            'c++', 'c#', 'ruby', 'php', 'scala', 'kotlin', 'swift', 'dart',
            'elixir', 'clojure', 'haskell', 'r lang',
            # Frontend
            'react', 'angular', 'vue', 'vue.js', 'next.js', 'nextjs', 'nuxt',
            'svelte', 'tailwind', 'webpack', 'vite',
            # Backend
            'node.js', 'nodejs', 'django', 'flask', 'fastapi', 'spring',
            'spring boot', 'express', 'rails', 'laravel', 'gin', 'fiber',
            '.net', 'asp.net',
            # Data
            'postgresql', 'postgres', 'mysql', 'mongodb', 'redis', 'elasticsearch',
            'cassandra', 'dynamodb', 'cockroachdb', 'neo4j', 'snowflake',
            'bigquery', 'redshift', 'clickhouse',
            # Cloud & Infra
            'aws', 'gcp', 'google cloud', 'azure', 'docker', 'kubernetes', 'k8s',
            'terraform', 'ansible', 'pulumi', 'cloudflare',
            # Messaging & Streaming
            'kafka', 'rabbitmq', 'sqs', 'kinesis', 'pulsar', 'nats',
            # ML/AI
            'tensorflow', 'pytorch', 'scikit-learn', 'hugging face', 'mlflow',
            'kubeflow', 'sagemaker', 'openai',
            # DevOps & CI/CD
            'jenkins', 'github actions', 'circleci', 'gitlab ci', 'argo',
            'datadog', 'grafana', 'prometheus', 'splunk', 'new relic',
            # Mobile
            'react native', 'flutter', 'swiftui', 'jetpack compose',
            # Other
            'graphql', 'grpc', 'rest api', 'microservices', 'monolith',
            'event-driven', 'serverless', 'lambda',
        }

        text_lower = text.lower()
        found = []
        for tech in tech_terms:
            if tech in text_lower:
                found.append(tech)

        return sorted(set(found))

    # ── Culture & Glassdoor Research ─────────────────────────────────────

    def _research_culture(self, company):
        """Search for company culture signals from Glassdoor and other sources."""
        queries = [
            f"{company} glassdoor reviews culture",
            f"{company} company culture work environment",
            f"{company} employee reviews pros cons",
        ]

        all_results = []
        for q in queries:
            results = self._search(q, max_results=3)
            all_results.extend(results)

        # Deduplicate
        seen = set()
        unique = []
        for r in all_results:
            if r['url'] not in seen:
                seen.add(r['url'])
                unique.append(r)

        # Extract culture themes
        themes = self._extract_culture_themes(
            ' '.join(r['snippet'] for r in unique)
        )

        return {
            'sources': unique[:5],
            'themes': themes
        }

    def _extract_culture_themes(self, text):
        """Extract culture themes from review snippets."""
        culture_signals = {
            'fast-paced': ['fast-paced', 'fast paced', 'move fast', 'high velocity', 'rapid'],
            'work-life balance': ['work-life balance', 'work life balance', 'flexible hours', 'remote friendly'],
            'collaborative': ['collaborative', 'teamwork', 'team-oriented', 'cross-functional'],
            'innovative': ['innovative', 'cutting-edge', 'cutting edge', 'state of the art'],
            'startup culture': ['startup', 'scrappy', 'wear many hats', 'ambiguity'],
            'mission-driven': ['mission-driven', 'mission driven', 'impact', 'making a difference'],
            'competitive': ['competitive', 'high Performance', 'results-driven'],
            'learning culture': ['learning', 'growth', 'development', 'mentorship'],
            'inclusive': ['inclusive', 'diversity', 'belonging', 'dei'],
            'bureaucratic': ['bureaucratic', 'slow process', 'red tape', 'corporate'],
            'high pressure': ['high pressure', 'demanding', 'burnout', 'long hours', 'stressful'],
            'transparent': ['transparent', 'open communication', 'feedback culture'],
        }

        text_lower = text.lower()
        found = {}
        for theme, keywords in culture_signals.items():
            for kw in keywords:
                if kw in text_lower:
                    found[theme] = True
                    break

        return list(found.keys())

    # ── Engineering Blog Research ────────────────────────────────────────

    def _research_eng_blog(self, company):
        """Search for the company's engineering blog posts."""
        queries = [
            f"{company} engineering blog",
            f"{company} tech blog architecture",
        ]

        all_results = []
        for q in queries:
            results = self._search(q, max_results=4)
            all_results.extend(results)

        # Deduplicate
        seen = set()
        unique = []
        for r in all_results:
            if r['url'] not in seen:
                seen.add(r['url'])
                unique.append(r)

        return {
            'posts': unique[:5],
            'topics': self._extract_tech_keywords(
                ' '.join(r['snippet'] for r in unique)
            )
        }

    # ── GitHub Research ──────────────────────────────────────────────────

    def _research_github(self, company):
        """Search GitHub for the company's public repos and extract language stats."""
        # Normalize company name for GitHub org search
        org_name = company.lower().replace(' ', '').replace('.', '').replace(',', '')
        alt_org = company.lower().replace(' ', '-')

        repos = []
        languages = {}

        for org in [org_name, alt_org]:
            try:
                url = f"https://api.github.com/orgs/{org}/repos"
                resp = self.session.get(url, params={
                    'sort': 'stars',
                    'per_page': 10,
                    'type': 'public'
                }, timeout=10)

                if resp.status_code == 200:
                    data = resp.json()
                    for repo in data:
                        repos.append({
                            'name': repo.get('name', ''),
                            'description': repo.get('description', ''),
                            'language': repo.get('language', ''),
                            'stars': repo.get('stargazers_count', 0),
                            'url': repo.get('html_url', '')
                        })
                        lang = repo.get('language')
                        if lang:
                            languages[lang] = languages.get(lang, 0) + 1
                    if repos:
                        break  # Found the right org
            except Exception:
                continue

        return {
            'repos': repos[:10],
            'languages': dict(sorted(languages.items(), key=lambda x: x[1], reverse=True)),
            'org_name': org_name if repos else None
        }

    # ── Interview Experience Research ────────────────────────────────────

    def _research_interviews(self, company, role):
        """Search for interview experiences at this company."""
        queries = [
            f"{company} {role} interview experience",
            f"{company} interview process glassdoor",
            f"{company} technical interview questions",
        ]

        all_results = []
        for q in queries:
            results = self._search(q, max_results=3)
            all_results.extend(results)

        seen = set()
        unique = []
        for r in all_results:
            if r['url'] not in seen:
                seen.add(r['url'])
                unique.append(r)

        return {
            'sources': unique[:5]
        }

    # ── Company Info Research ────────────────────────────────────────────

    def _research_company_info(self, company):
        """Get basic company information."""
        results = self._search(f"{company} company about", max_results=3)

        info = {
            'description': '',
            'industry': '',
            'sources': results[:3]
        }

        if results:
            info['description'] = results[0].get('snippet', '')

        return info
