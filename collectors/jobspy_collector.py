"""
JobSpy collector implementation.
Uses the python-jobspy library to scrape jobs from multiple sources.
"""
from typing import List, Optional
from datetime import datetime
import logging

from .base import BaseCollector, JobPosting, CollectorConfig, CollectorError

logger = logging.getLogger(__name__)


class JobSpyCollector(BaseCollector):
    """Collector using python-jobspy library."""
    
    # Map our source names to JobSpy site names
    SOURCE_MAPPING = {
        'indeed': 'indeed',
        'linkedin': 'linkedin',
        'glassdoor': 'glassdoor',
        'google': 'google'
    }
    
    def __init__(self, source_name):
        super().__init__(source_name)
        self._jobspy_available = None  # lazy — not checked yet

    def _check_jobspy_available(self) -> bool:
        """Check if JobSpy library is available (lazy, called only when needed)."""
        if self._jobspy_available is None:
            try:
                from jobspy import scrape_jobs  # noqa - just checking availability
                self._jobspy_available = True
            except ImportError:
                self._jobspy_available = False
                logger.warning("python-jobspy not installed. Install with: pip install python-jobspy")
        return self._jobspy_available
    
    def is_available(self) -> bool:
        """Check if JobSpy is available."""
        return self._jobspy_available
    
    def fetch_jobs(self, config: CollectorConfig) -> List[JobPosting]:
        """Fetch jobs using JobSpy.
        
        Args:
            config: Collector configuration
            
        Returns:
            List of JobPosting objects
            
        Raises:
            CollectorError: If fetching fails
        """
        if not self.is_available():
            raise CollectorError(
                self.source_name,
                "python-jobspy is not installed"
            )
        
        try:
            from jobspy import scrape_jobs
        except ImportError as e:
            raise CollectorError(
                self.source_name,
                "Failed to import jobspy",
                e
            )
        
        all_jobs = []
        
        # Get the JobSpy site name
        site_name = self.SOURCE_MAPPING.get(self.source_name, self.source_name)
        
        # Fetch for each search term and location combination
        for search_term in config.search_terms:
            for location in config.locations:
                try:
                    logger.info(
                        f"Fetching from {self.source_name}: "
                        f"term='{search_term}', location='{location}'"
                    )
                    
                    # Build scrape_jobs parameters
                    scrape_params = {
                        'site_name': site_name,
                        'search_term': search_term,
                        'location': location,
                        'results_wanted': config.results_wanted,
                        'hours_old': config.hours_old,
                        'distance': getattr(config, 'distance', 50),
                    }
                    
                    # Add optional parameters if present
                    if getattr(config, 'is_remote', False):
                        scrape_params['is_remote'] = True
                    
                    # Add job_type if specified
                    if config.job_types and len(config.job_types) == 1:
                        # JobSpy accepts single job_type string
                        scrape_params['job_type'] = config.job_types[0]
                    
                    # LinkedIn specific: fetch full descriptions (slower)
                    if site_name == 'linkedin' and getattr(config, 'linkedin_fetch_description', False):
                        scrape_params['linkedin_fetch_description'] = True
                    
                    # Map location to country_indeed parameter (for Indeed/Glassdoor)
                    # JobSpy expects specific country names
                    country_mapping = {
                        'israel': 'Israel',
                        'usa': 'USA',
                        'united states': 'USA',
                        'us': 'USA',
                        'canada': 'Canada',
                        'uk': 'UK',
                        'united kingdom': 'UK',
                        'australia': 'Australia',
                        'germany': 'Germany',
                        'france': 'France',
                        'india': 'India',
                    }
                    
                    # Only add country_indeed for Indeed/Glassdoor
                    if site_name in ['indeed', 'glassdoor']:
                        location_lower = location.lower()
                        for key, value in country_mapping.items():
                            if key in location_lower:
                                scrape_params['country_indeed'] = value
                                break
                    
                    logger.debug(f"JobSpy parameters: {scrape_params}")
                    
                    # Call JobSpy scraper
                    jobs_df = scrape_jobs(**scrape_params)
                    
                    if jobs_df is None or jobs_df.empty:
                        logger.info(f"No jobs found for '{search_term}' in '{location}'")
                        continue
                    
                    logger.info(f"Raw results from JobSpy: {len(jobs_df)} jobs")
                    
                    # Convert DataFrame to JobPosting objects
                    parsed_count = 0
                    for idx, row in jobs_df.iterrows():
                        try:
                            job = self._parse_jobspy_row(row)
                            if job:
                                all_jobs.append(job)
                                parsed_count += 1
                        except Exception as e:
                            logger.warning(f"Failed to parse job row {idx}: {e}")
                            continue
                    
                    logger.info(f"Successfully parsed {parsed_count}/{len(jobs_df)} jobs from {self.source_name}")
                
                except Exception as e:
                    logger.error(
                        f"Error fetching jobs for '{search_term}' in '{location}': {e}",
                        exc_info=True
                    )
                    # Continue with other search terms instead of failing completely
                    continue
        
        # Remove duplicates based on URL
        unique_jobs = self._deduplicate_by_url(all_jobs)
        
        logger.info(
            f"Total jobs fetched from {self.source_name}: {len(unique_jobs)} "
            f"(removed {len(all_jobs) - len(unique_jobs)} duplicates)"
        )
        
        return unique_jobs
    
    def _parse_jobspy_row(self, row) -> Optional[JobPosting]:
        """Parse a JobSpy DataFrame row into a JobPosting.
        
        Args:
            row: Pandas DataFrame row
            
        Returns:
            JobPosting object or None if parsing fails
        """
        try:
            # JobSpy column names (may vary by version)
            # Common columns: title, company, location, job_url, description, date_posted
            
            title = row.get('title') or ''
            company = row.get('company') or ''
            url = row.get('job_url') or row.get('url') or ''
            
            # Convert to string and strip None values
            title = str(title).strip() if title and title != 'None' else ''
            company = str(company).strip() if company and company != 'None' else ''
            url = str(url).strip() if url and url != 'None' else ''
            
            if not title or not company or not url:
                logger.debug(f"Skipping job with missing data: title={bool(title)}, company={bool(company)}, url={bool(url)}")
                return None
            
            # Parse location and remote status
            location = row.get('location') or ''
            location = str(location).strip() if location and location != 'None' else ''
            is_remote = False
            
            if location:
                location_lower = location.lower()
                is_remote = any(
                    keyword in location_lower 
                    for keyword in ['remote', 'anywhere', 'work from home']
                )
            
            # Parse description
            description = row.get('description') or ''
            if description and description != 'None':
                description = str(description)
                description = self._clean_description(description)
            else:
                description = ''
            
            # Parse date
            date_posted = None
            date_str = row.get('date_posted') or ''
            if date_str and date_str != 'None':
                date_posted = self._parse_date(str(date_str))
            
            # External ID
            external_id = row.get('job_id') or row.get('id') or ''
            external_id = str(external_id).strip() if external_id and external_id != 'None' else ''
            
            return JobPosting(
                title=title,
                company=company,
                url=url,
                source=self.source_name,
                location=location if location else None,
                is_remote=is_remote,
                description=description if description else None,
                posted_date=date_posted,
                external_id=external_id if external_id else None,
                raw_data=row.to_dict()
            )
        
        except Exception as e:
            logger.warning(f"Failed to parse JobSpy row: {e}")
            return None
    
    def _deduplicate_by_url(self, jobs: List[JobPosting]) -> List[JobPosting]:
        """Remove duplicate jobs based on URL.
        
        Args:
            jobs: List of JobPosting objects
            
        Returns:
            List with duplicates removed
        """
        seen_urls = set()
        unique_jobs = []
        
        for job in jobs:
            if job.url not in seen_urls:
                seen_urls.add(job.url)
                unique_jobs.append(job)
        
        return unique_jobs


class MultiSourceCollector:
    """Collector that aggregates results from multiple sources."""
    
    def __init__(self, sources: List[str] = None):
        """Initialize multi-source collector.
        
        Args:
            sources: List of source names to use. If None, uses all available.
        """
        if sources is None:
            sources = ['indeed', 'linkedin', 'glassdoor']
        
        self.collectors = [JobSpyCollector(source) for source in sources]
    
    def fetch_jobs(self, config: CollectorConfig) -> List[JobPosting]:
        """Fetch jobs from all sources.
        
        Args:
            config: Collector configuration
            
        Returns:
            Combined list of JobPosting objects from all sources
        """
        all_jobs = []
        
        for collector in self.collectors:
            if not collector.is_available():
                logger.warning(f"Skipping unavailable collector: {collector.source_name}")
                continue
            
            try:
                jobs = collector.fetch_jobs(config)
                all_jobs.extend(jobs)
                logger.info(f"Collected {len(jobs)} jobs from {collector.source_name}")
            except CollectorError as e:
                logger.error(f"Failed to collect from {collector.source_name}: {e}")
                # Continue with other sources
                continue
        
        # Remove cross-source duplicates
        unique_jobs = self._deduplicate_by_url(all_jobs)
        
        logger.info(
            f"Total unique jobs collected: {len(unique_jobs)} "
            f"(removed {len(all_jobs) - len(unique_jobs)} cross-source duplicates)"
        )
        
        return unique_jobs
    
    def _deduplicate_by_url(self, jobs: List[JobPosting]) -> List[JobPosting]:
        """Remove duplicate jobs based on URL across all sources."""
        seen_urls = set()
        unique_jobs = []
        
        for job in jobs:
            if job.url not in seen_urls:
                seen_urls.add(job.url)
                unique_jobs.append(job)
        
        return unique_jobs
    
    def get_available_sources(self) -> List[str]:
        """Get list of available source names."""
        return [
            c.source_name 
            for c in self.collectors 
            if c.is_available()
        ]
