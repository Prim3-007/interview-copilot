"""
NLP Analysis Module — Interview Copilot
Extracts skills, matches JD vs Resume, performs gap analysis.
Uses KeyBERT + sentence-transformers (free HuggingFace models).
"""

import re
from collections import defaultdict

# Lazy-load heavy ML models to speed up import
_kw_model = None
_embedder = None


def _get_kw_model():
    global _kw_model
    if _kw_model is None:
        from keybert import KeyBERT
        _kw_model = KeyBERT('all-MiniLM-L6-v2')
    return _kw_model


def _get_embedder():
    global _embedder
    if _embedder is None:
        from sentence_transformers import SentenceTransformer
        _embedder = SentenceTransformer('all-MiniLM-L6-v2')
    return _embedder


class ResumeAnalyzer:
    """Analyzes JD and Resume text to extract skills, match them, and identify gaps."""

    # ── Curated Skill Categories ─────────────────────────────────────────
    SKILL_CATEGORIES = {
        'languages': {
            'python', 'java', 'javascript', 'typescript', 'go', 'golang', 'rust',
            'c++', 'c#', 'ruby', 'php', 'scala', 'kotlin', 'swift', 'dart',
            'sql', 'r', 'matlab', 'perl', 'lua', 'elixir', 'clojure', 'haskell',
            'objective-c', 'shell', 'bash',
        },
        'frontend': {
            'react', 'angular', 'vue', 'svelte', 'next.js', 'nextjs', 'nuxt',
            'html', 'css', 'sass', 'tailwind', 'bootstrap', 'webpack', 'vite',
            'redux', 'mobx', 'zustand', 'jquery', 'ember',
        },
        'backend': {
            'node.js', 'nodejs', 'django', 'flask', 'fastapi', 'spring',
            'spring boot', 'express', 'rails', 'laravel', 'gin', 'fiber',
            'asp.net', '.net', 'graphql', 'grpc', 'rest', 'api design',
            'microservices', 'monolith', 'serverless',
        },
        'databases': {
            'postgresql', 'postgres', 'mysql', 'mongodb', 'redis', 'elasticsearch',
            'cassandra', 'dynamodb', 'neo4j', 'sqlite', 'oracle', 'sql server',
            'cockroachdb', 'couchdb', 'memcached', 'clickhouse',
        },
        'cloud_infra': {
            'aws', 'gcp', 'google cloud', 'azure', 'docker', 'kubernetes', 'k8s',
            'terraform', 'ansible', 'pulumi', 'cloudformation', 'helm',
            'ci/cd', 'jenkins', 'github actions', 'circleci', 'gitlab ci',
            'nginx', 'apache', 'linux', 'cloudflare',
        },
        'data_ml': {
            'machine learning', 'deep learning', 'tensorflow', 'pytorch',
            'scikit-learn', 'pandas', 'numpy', 'spark', 'hadoop', 'airflow',
            'kafka', 'kinesis', 'flink', 'dbt', 'snowflake', 'bigquery',
            'redshift', 'data pipeline', 'etl', 'data engineering',
            'nlp', 'computer vision', 'mlops', 'llm', 'langchain',
        },
        'soft_skills': {
            'leadership', 'communication', 'teamwork', 'collaboration',
            'problem solving', 'critical thinking', 'project management',
            'mentoring', 'agile', 'scrum', 'kanban', 'cross-functional',
            'stakeholder management', 'presentation', 'ownership', 'initiative',
        },
        'domain': {
            'fintech', 'healthtech', 'edtech', 'e-commerce', 'saas', 'b2b',
            'b2c', 'marketplace', 'payments', 'security', 'compliance',
            'gdpr', 'hipaa', 'pci', 'soc2', 'accessibility', 'a11y',
        },
    }

    def analyze(self, jd_text, resume_text, research_data=None):
        """
        Full analysis pipeline:
        1. Extract skills from JD and Resume
        2. Match skills with semantic similarity
        3. Identify gaps, strengths, and transferable skills
        4. Analyze experience timeline
        5. Calculate overall match score
        """
        import sys
        print('[Analyzer] Starting analysis...', flush=True)

        # Extract keywords/skills
        print('[Analyzer] Extracting JD skills...', flush=True)
        jd_skills = self._extract_skills(jd_text)
        print(f'[Analyzer] JD skills: {len(jd_skills)}', flush=True)

        print('[Analyzer] Extracting Resume skills...', flush=True)
        resume_skills = self._extract_skills(resume_text)
        print(f'[Analyzer] Resume skills: {len(resume_skills)}', flush=True)

        # Categorize
        jd_categorized = self._categorize_skills(jd_skills)
        resume_categorized = self._categorize_skills(resume_skills)

        # Add research-discovered technologies
        if research_data and research_data.get('tech_stack'):
            detected = research_data['tech_stack'].get('detected_technologies', [])
            for tech in detected:
                if tech not in [s['skill'] for s in jd_skills]:
                    jd_skills.append({'skill': tech, 'score': 0.3, 'source': 'research'})

        # Match & gap analysis
        print('[Analyzer] Cross-referencing skills...', flush=True)
        green_flags, yellow_flags, red_flags = self._cross_reference(
            jd_skills, resume_skills
        )
        print(f'[Analyzer] Green={len(green_flags)}, Yellow={len(yellow_flags)}, Red={len(red_flags)}', flush=True)

        # Experience analysis
        experience = self._analyze_experience(resume_text)

        # Extract role requirements
        requirements = self._extract_requirements(jd_text)

        # Overall match score
        match_score = self._calculate_match_score(green_flags, yellow_flags, red_flags)
        print(f'[Analyzer] Match score: {match_score}', flush=True)

        return {
            'jd_skills': jd_skills,
            'resume_skills': resume_skills,
            'jd_categorized': jd_categorized,
            'resume_categorized': resume_categorized,
            'green_flags': green_flags,
            'yellow_flags': yellow_flags,
            'red_flags': red_flags,
            'experience': experience,
            'requirements': requirements,
            'match_score': match_score,
        }

    def _extract_skills(self, text):
        """Extract skills using KeyBERT (embedding-based keyword extraction)."""
        if not text or len(text.strip()) < 20:
            return []

        kw_model = _get_kw_model()

        # Extract keyphrases using MMR for diversity (NOT max_sum, which causes
        # combinatorial explosion with C(nr_candidates, top_n) combinations)
        keywords = kw_model.extract_keywords(
            text,
            keyphrase_ngram_range=(1, 3),
            stop_words='english',
            top_n=20,
            use_mmr=True,
            diversity=0.7,
        )

        # Also do exact matching against our curated skill list
        text_lower = text.lower()
        curated_matches = []
        all_skills = set()
        for category, skills in self.SKILL_CATEGORIES.items():
            for skill in skills:
                if skill in text_lower:
                    all_skills.add(skill)
                    curated_matches.append({
                        'skill': skill,
                        'score': 0.9,  # High confidence for exact matches
                        'category': category,
                    })

        # Merge KeyBERT results with curated matches
        result = []
        seen = set()

        # Curated matches first (higher quality)
        for cm in curated_matches:
            if cm['skill'] not in seen:
                seen.add(cm['skill'])
                result.append(cm)

        # Then KeyBERT results
        for kw, score in keywords:
            kw_clean = kw.lower().strip()
            if kw_clean not in seen and len(kw_clean) > 2:
                seen.add(kw_clean)
                result.append({
                    'skill': kw_clean,
                    'score': round(score, 3),
                    'category': self._categorize_single(kw_clean),
                })

        return result

    def _categorize_single(self, skill):
        """Categorize a single skill."""
        skill_lower = skill.lower()
        for category, skills in self.SKILL_CATEGORIES.items():
            if skill_lower in skills:
                return category
        return 'other'

    def _categorize_skills(self, skills):
        """Group skills by category."""
        categorized = defaultdict(list)
        for s in skills:
            cat = s.get('category', self._categorize_single(s['skill']))
            categorized[cat].append(s['skill'])
        return dict(categorized)

    def _cross_reference(self, jd_skills, resume_skills):
        """
        Compare JD requirements against Resume using semantic similarity.
        Returns green flags, yellow flags, and red flags.
        """
        embedder = _get_embedder()

        jd_skill_names = [s['skill'] for s in jd_skills]
        resume_skill_names = [s['skill'] for s in resume_skills]

        if not jd_skill_names or not resume_skill_names:
            return [], [], [{'skill': s, 'reason': 'No resume skills to match'}
                           for s in jd_skill_names]

        # Compute embeddings (use numpy, NOT PyTorch tensors, to avoid deadlocks in Flask)
        import numpy as np
        print('[Analyzer] Computing JD embeddings...', flush=True)
        jd_embeddings = embedder.encode(jd_skill_names, convert_to_numpy=True)
        print('[Analyzer] Computing Resume embeddings...', flush=True)
        resume_embeddings = embedder.encode(resume_skill_names, convert_to_numpy=True)

        # Compute cosine similarity matrix using numpy
        print('[Analyzer] Computing similarity matrix...', flush=True)
        jd_norm = jd_embeddings / (np.linalg.norm(jd_embeddings, axis=1, keepdims=True) + 1e-8)
        res_norm = resume_embeddings / (np.linalg.norm(resume_embeddings, axis=1, keepdims=True) + 1e-8)
        sim_matrix = np.dot(jd_norm, res_norm.T)

        green_flags = []  # Direct matches (similarity > 0.7)
        yellow_flags = []  # Transferable (0.4 < similarity <= 0.7)
        red_flags = []  # Gaps (similarity <= 0.4)

        for i, jd_skill in enumerate(jd_skill_names):
            max_sim = float(sim_matrix[i].max())
            best_match_idx = int(sim_matrix[i].argmax())
            best_match = resume_skill_names[best_match_idx]

            if max_sim > 0.7:
                green_flags.append({
                    'skill': jd_skill,
                    'matched_with': best_match,
                    'similarity': round(max_sim, 2),
                })
            elif max_sim > 0.4:
                yellow_flags.append({
                    'skill': jd_skill,
                    'closest_match': best_match,
                    'similarity': round(max_sim, 2),
                    'positioning': f"'{best_match}' is transferable to '{jd_skill}'",
                })
            else:
                red_flags.append({
                    'skill': jd_skill,
                    'similarity': round(max_sim, 2),
                    'reason': f"No strong match found in resume (best: '{best_match}' at {max_sim:.0%})",
                })

        return green_flags, yellow_flags, red_flags

    def _analyze_experience(self, resume_text):
        """Extract experience timeline and flag tenure concerns."""
        experience = {
            'roles': [],
            'total_years': 0,
            'tenure_concerns': [],
            'achievements': [],
        }

        # Extract years of experience mentions
        yoe_patterns = [
            r'(\d+)\+?\s*years?\s*(?:of\s+)?experience',
            r'(\d+)\+?\s*yrs?\s*(?:of\s+)?experience',
        ]
        for pattern in yoe_patterns:
            match = re.search(pattern, resume_text, re.IGNORECASE)
            if match:
                experience['total_years'] = int(match.group(1))
                break

        # Extract date ranges for roles (common resume formats)
        date_patterns = [
            # "Jan 2020 – Present", "2020 - 2023", etc.
            r'(\w+\s+\d{4})\s*[-–—]\s*((?:\w+\s+\d{4})|[Pp]resent|[Cc]urrent)',
            r'(\d{4})\s*[-–—]\s*((?:\d{4})|[Pp]resent|[Cc]urrent)',
        ]

        lines = resume_text.split('\n')
        for line in lines:
            for pattern in date_patterns:
                match = re.search(pattern, line)
                if match:
                    start = match.group(1)
                    end = match.group(2)
                    experience['roles'].append({
                        'line': line.strip()[:100],
                        'start': start,
                        'end': end,
                    })

        # Extract quantified achievements
        achievement_patterns = [
            r'(?:increased|improved|reduced|grew|saved|generated|achieved|delivered|built|led|managed|launched|scaled)\s+.*?\d+',
        ]
        for line in lines:
            for pattern in achievement_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    clean = line.strip().lstrip('•-–*').strip()
                    if clean and len(clean) > 15:
                        experience['achievements'].append(clean[:200])
                    break

        return experience

    def _extract_requirements(self, jd_text):
        """Extract structured requirements from JD text."""
        requirements = {
            'must_have': [],
            'nice_to_have': [],
            'years_experience': None,
            'education': None,
            'role_level': None,
        }

        # YoE
        yoe_match = re.search(
            r'(\d+)\+?\s*years?\s*(?:of\s+)?(?:experience|exp)', jd_text, re.IGNORECASE
        )
        if yoe_match:
            requirements['years_experience'] = int(yoe_match.group(1))

        # Education
        edu_patterns = [
            r"(?:bachelor'?s?|master'?s?|phd|doctorate|bs|ms|ba|ma)\s*(?:degree)?\s*(?:in\s+[\w\s]+)?",
        ]
        for pattern in edu_patterns:
            match = re.search(pattern, jd_text, re.IGNORECASE)
            if match:
                requirements['education'] = match.group(0).strip()
                break

        # Role level
        level_keywords = {
            'senior': ['senior', 'sr.', 'sr ', 'lead', 'principal', 'staff'],
            'mid': ['mid-level', 'mid level', 'intermediate'],
            'junior': ['junior', 'jr.', 'jr ', 'entry-level', 'entry level', 'associate'],
            'manager': ['manager', 'director', 'head of', 'vp of'],
        }
        jd_lower = jd_text.lower()
        for level, keywords in level_keywords.items():
            for kw in keywords:
                if kw in jd_lower:
                    requirements['role_level'] = level
                    break
            if requirements['role_level']:
                break

        return requirements

    def _calculate_match_score(self, green_flags, yellow_flags, red_flags):
        """Calculate an overall match score (0-100)."""
        total = len(green_flags) + len(yellow_flags) + len(red_flags)
        if total == 0:
            return 50

        green_weight = 1.0
        yellow_weight = 0.5
        red_weight = 0.0

        score = (
            len(green_flags) * green_weight +
            len(yellow_flags) * yellow_weight +
            len(red_flags) * red_weight
        ) / total * 100

        return round(min(score, 100), 1)
