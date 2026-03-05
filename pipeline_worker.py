#!/usr/bin/env python3
"""
Pipeline Worker — Runs the full analysis pipeline as a standalone process.
Called by app.py via subprocess to avoid WSGI/KeyBERT deadlock issues.

Usage:
    echo '{"jd_text": "...", "resume_text": "...", "company": "...", "role": "..."}' | python3 pipeline_worker.py --output /tmp/result.json

Outputs a JSON file to the path specified by --output.
"""

import sys
import os
import argparse
import json
import traceback
import warnings
import logging

# ── Redirect ALL non-JSON output to stderr ───────────────────────────
# This is critical: model loading (KeyBERT, sentence-transformers, tqdm)
# prints warnings and progress bars to stdout by default — we need to
# keep stdout clean for the JSON result.

# Suppress Python warnings from cluttering stdout
warnings.filterwarnings('ignore')

# Redirect logging to stderr
logging.basicConfig(stream=sys.stderr)

# Monkey-patch tqdm to use stderr
os.environ['TQDM_DISABLE'] = '1'

# Also set HF environment variables to reduce noise
os.environ['TRANSFORMERS_VERBOSITY'] = 'error'
os.environ['HF_HUB_DISABLE_PROGRESS_BARS'] = '1'
os.environ['TOKENIZERS_PARALLELISM'] = 'false'


def run_pipeline(jd_text, resume_text, company, role):
    """Run the full analysis pipeline and return results dict."""
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    OUTPUT_DIR = os.path.join(BASE_DIR, 'output')
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Step 1: Web Research
    print('[Worker] Step 1: Web Research...', file=sys.stderr, flush=True)
    from researcher import WebResearcher
    researcher = WebResearcher()
    research_data = {}
    if company.strip():
        research_data = researcher.research_company(company, role)
    print(f'[Worker] Step 1 done. Errors: {research_data.get("errors", [])}', file=sys.stderr, flush=True)

    # Step 2: NLP Analysis
    print('[Worker] Step 2: NLP Analysis...', file=sys.stderr, flush=True)
    from analyzer import ResumeAnalyzer
    analyzer_obj = ResumeAnalyzer()
    analysis = analyzer_obj.analyze(jd_text, resume_text, research_data)
    print(f'[Worker] Step 2 done. Score: {analysis.get("match_score")}', file=sys.stderr, flush=True)

    # Step 3: Generate Prep Package
    print('[Worker] Step 3: Generating package...', file=sys.stderr, flush=True)
    from generator import PrepPackageGenerator
    gen = PrepPackageGenerator()
    prep_package = gen.generate(company, role, analysis, research_data)
    print(f'[Worker] Step 3 done. Length: {len(prep_package)}', file=sys.stderr, flush=True)

    # Step 4: Save to file
    safe_company = ''.join(
        c if c.isalnum() or c in ' _-' else '' for c in company
    ).strip().replace(' ', '_')
    filename = f"{safe_company or 'Candidate'}_Prep_Package.md"
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, 'w') as f:
        f.write(prep_package)

    return {
        'success': True,
        'prep_package': prep_package,
        'filename': filename,
        'match_score': analysis.get('match_score', 0),
        'green_flags': len(analysis.get('green_flags', [])),
        'yellow_flags': len(analysis.get('yellow_flags', [])),
        'red_flags': len(analysis.get('red_flags', [])),
        'research_errors': research_data.get('errors', []) if research_data else [],
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True, help='Path to output JSON file')
    args = parser.parse_args()

    result_file = args.output

    try:
        # Read input from stdin
        input_data = json.loads(sys.stdin.read())

        result = run_pipeline(
            jd_text=input_data['jd_text'],
            resume_text=input_data['resume_text'],
            company=input_data.get('company', ''),
            role=input_data.get('role', ''),
        )

        # Write result to the specified output file
        with open(result_file, 'w') as f:
            json.dump(result, f)
        
        print(f'[Worker] Successfully wrote results to {result_file}', file=sys.stderr)

    except Exception as e:
        traceback.print_exc(file=sys.stderr)
        
        # Write error to output file so Flask can read it
        with open(result_file, 'w') as f:
            json.dump({
                'success': False,
                'error': str(e),
            }, f)
