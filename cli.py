#!/usr/bin/env python3
"""
Command-line interface for JobMatch Resume Tailor.
"""
import os
import sys
import argparse
import hashlib
from datetime import datetime
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
import yaml

from utils.db import get_db_manager, Run, Job, JobScore
from utils.logging_config import get_logger, RunLogger
from collectors.base import CollectorConfig
from collectors.jobspy_collector import MultiSourceCollector

# Load environment variables
load_dotenv()

logger = get_logger()


def load_config() -> dict:
    """Load profile configuration from YAML."""
    config_path = Path('config/profile.yaml')
    if not config_path.exists():
        logger.error(f"Configuration file not found: {config_path}")
        sys.exit(1)
    
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def init_db(args):
    """Initialize the database."""
    logger.info("Initializing database...")
    
    db = get_db_manager()
    
    # Create tables
    db.create_tables()
    
    logger.info(f"Database initialized at: {db.db_path}")
    logger.info("Tables created: runs, jobs, job_scores, applications, resume_variants")


def fetch_jobs(args):
    """Fetch new jobs from configured sources."""
    with RunLogger(logger, "FETCH") as run_logger:
        # Check if mock mode requested
        if args.mock:
            logger.info("🎭 MOCK MODE ENABLED - Using sample data")
        
        # Load configuration
        config = load_config()
        
        # Create collector config
        collector_config = CollectorConfig(
            search_terms=config['fetch']['search_terms'],
            locations=config['locations'],
            results_wanted=args.max_results,
            hours_old=config['fetch'].get('hours_old', 168),
            job_types=config['fetch'].get('job_type', ['fulltime', 'internship'])
        )
        
        # Compute query hash for deduplication
        query_str = f"{collector_config.search_terms}{collector_config.locations}"
        query_hash = hashlib.md5(query_str.encode()).hexdigest()
        
        # Initialize database
        db = get_db_manager()
        
        with db.get_session() as session:
            # Create new run
            run = Run(
                started_at=datetime.utcnow(),
                query_hash=query_hash,
                status='running'
            )
            session.add(run)
            session.flush()  # Get the run ID
            
            run_id = run.id
            run_logger.add_stat("Run ID", run_id)
            run_logger.add_stat("Query Hash", query_hash)
            
            # Initialize collector
            sources = config['fetch']['sources']
            run_logger.log_progress(f"Initializing collectors for sources: {sources}")
            
            if args.mock:
                        from collectors.mock_collector import MockCollector
                        
                        class MockMultiCollector:
                            def __init__(self, sources):
                                self.sources = sources
                                self._collectors = [MockCollector(s) for s in sources]
                            def get_available_sources(self):
                                return self.sources
                            def fetch_jobs(self, config):
                                from collectors.mock_collector import MockCollector
                                all_jobs = []
                                for c in self._collectors:
                                    all_jobs.extend(c.fetch_jobs(config))
                                return all_jobs

                        collector = MockMultiCollector(sources=sources)
            else:
                collector = MultiSourceCollector(sources=sources)
            
            available_sources = collector.get_available_sources()
            
            if not available_sources:
                logger.error("No collectors available! Make sure python-jobspy is installed.")
                run.status = 'failed'
                return
            
            run_logger.log_progress(f"Available sources: {available_sources}")
            
            # Fetch jobs
            run_logger.log_progress("Fetching jobs...")
            try:
                job_postings = collector.fetch_jobs(collector_config)
                run_logger.add_stat("Jobs fetched from sources", len(job_postings))
            except Exception as e:
                logger.error(f"Failed to fetch jobs: {e}", exc_info=True)
                run.status = 'failed'
                return
            
            if not job_postings:
                logger.warning("No jobs were fetched! Check your configuration or try different search terms.")
                run.status = 'completed'
                run.jobs_fetched = 0
                run.finished_at = datetime.utcnow()
                run_logger.add_stat("New jobs", 0)
                return
            
            # Store jobs in database
            new_jobs = 0
            duplicate_jobs = 0
            
            for i, job_posting in enumerate(job_postings, 1):
                run_logger.log_progress(
                    f"Storing job: {job_posting.company} - {job_posting.title}",
                    i,
                    len(job_postings)
                )
                
                job_dict = job_posting.to_dict()
                job_dict.pop('url', None)  
                job, created = db.get_or_create_job(
                    session,
                    url=job_posting.url,
                    **job_dict,
                    first_seen_run_id=run_id
                )
                
                if created:
                    new_jobs += 1
                else:
                    duplicate_jobs += 1
            
            # Update run statistics
            run.jobs_fetched = new_jobs
            run.status = 'completed'
            run.finished_at = datetime.utcnow()
            
            run_logger.add_stat("New jobs", new_jobs)
            run_logger.add_stat("Duplicates skipped", duplicate_jobs)
            
            logger.info(f"✅ Fetch completed! Run ID: {run_id}")


def score_jobs(args):
    """Score jobs using configured method."""
    logger.info("Score command not yet implemented")
    logger.info("Coming in next stage: Stage 2 - Scoring & Filtering")


def generate_resume(args):
    """Generate tailored resume for a specific job."""
    logger.info("Generate resume command not yet implemented")
    logger.info("Coming in Stage 5 - Resume Generation")


def run_all(args):
    """Run complete pipeline: fetch, score, (optionally generate top resumes)."""
    logger.info("Running complete pipeline...")
    
    # Fetch
    logger.info("Step 1/2: Fetching jobs...")
    fetch_jobs(args)
    
    # Score
    logger.info("Step 2/2: Scoring jobs...")
    score_jobs(args)
    
    logger.info("✅ Pipeline completed!")
    logger.info("Launch dashboard with: streamlit run app.py")


def show_stats(args):
    """Show database statistics."""
    db = get_db_manager()
    
    with db.get_session() as session:
        total_runs = session.query(Run).count()
        total_jobs = session.query(Job).count()
        total_scores = session.query(JobScore).count()
        
        latest_run = db.get_latest_run(session)
        
        logger.info("="*60)
        logger.info("DATABASE STATISTICS")
        logger.info("="*60)
        logger.info(f"Total runs: {total_runs}")
        logger.info(f"Total jobs: {total_jobs}")
        logger.info(f"Total scores: {total_scores}")
        
        if latest_run:
            logger.info(f"\nLatest run:")
            logger.info(f"  ID: {latest_run.id}")
            logger.info(f"  Started: {latest_run.started_at}")
            logger.info(f"  Status: {latest_run.status}")
            logger.info(f"  Jobs fetched: {latest_run.jobs_fetched}")
        
        logger.info("="*60)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="JobMatch Resume Tailor - CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # init-db
    parser_init = subparsers.add_parser('init-db', help='Initialize database')
    parser_init.set_defaults(func=init_db)
    
    # fetch
    parser_fetch = subparsers.add_parser('fetch', help='Fetch new jobs')
    parser_fetch.add_argument(
        '--max-results',
        type=int,
        default=100,
        help='Maximum results to fetch (default: 100)'
    )
    parser_fetch.add_argument(
        '--mock',
        action='store_true',
        help='Use mock data for testing (no real API calls)'
    )
    parser_fetch.set_defaults(func=fetch_jobs)
    
    # score
    parser_score = subparsers.add_parser('score', help='Score jobs')
    parser_score.add_argument('--run-id', type=int, help='Specific run ID to score')
    parser_score.set_defaults(func=score_jobs)
    
    # generate-resume
    parser_gen = subparsers.add_parser('generate-resume', help='Generate resume for job')
    parser_gen.add_argument('--job-id', type=int, required=True, help='Job ID')
    parser_gen.set_defaults(func=generate_resume)
    
    # run-all
    parser_all = subparsers.add_parser('run-all', help='Run complete pipeline')
    parser_all.add_argument(
        '--max-results',
        type=int,
        default=100,
        help='Maximum results to fetch'
    )
    parser_all.add_argument(
        '--mock',
        action='store_true',
        help='Use mock data for testing'
    )
    parser_all.set_defaults(func=run_all)
    
    # stats
    parser_stats = subparsers.add_parser('stats', help='Show statistics')
    parser_stats.set_defaults(func=show_stats)
    
    # Parse arguments
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Run command
    try:
        args.func(args)
    except KeyboardInterrupt:
        logger.info("\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
